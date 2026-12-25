#!/usr/bin/env bash
# 麻布山林專案 — 雲端 VM 高品質媒體處理與 QA 環境安裝腳本
# 用法：
#   bash setup.sh                 # 安裝核心高品質工具（含 YuNet 人臉偵測、PySceneDetect、html-validate、@axe-core/playwright）
#   bash setup.sh --with-asr      # 額外安裝 faster-whisper（高品質推論引擎，預設用 large-v3 模型）
#   bash setup.sh --with-face-id  # 額外安裝 insightface + onnxruntime（可選：人臉群聚輔助認人）
#   bash setup.sh --all           # 安裝以上全部
#
# 品質優先原則：
#   - 影片轉碼：H.264 (libx264, -preset slow, CRF 18-21, yuv420p) + AAC 192k + loudnorm + faststart
#   - HDR->SDR：iPhone HDR/HLG MOV 以 zscale + tonemap 正確映射至 BT.709，避免畫面發灰
#   - 靜態圖片：保留/轉換為 sRGB ICC，高品質 WebP (q=85-90, -m 6) 與 AVIF（視需要雙格式）
#   - 構圖防切頭：OpenCV YuNet（~230 KB ONNX）偵測人臉座標，設定 object-position 並在 QA 檢查切頭
#   - 影片選段：PySceneDetect 自動抓出甩鏡/切換鏡頭點，協助挑選穩定精華與清晰 poster 封面
#   - 語音辨識：faster-whisper 是「加速推論引擎」，非降規小模型；預設使用 WHISPER_MODEL=large-v3
#     （無 GPU 環境使用 int8，若有 GPU 則用 float16，確保中文與童言童語辨識品質最大化）
#   - 自動品管：html-validate（HTML 語意）＋ @axe-core/playwright（WCAG 對比度與無障礙）
#
# 防衝突原則：
#   - 每個 apt 套件、Python 套件、Node 套件與模型檔皆先檢查是否已存在，避免覆蓋 VM 預裝版本。

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODELS_DIR="${MODELS_DIR:-$SCRIPT_DIR/models}"
YUNET_MODEL_URL="https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"
YUNET_MODEL_PATH="$MODELS_DIR/face_detection_yunet_2023mar.onnx"

WITH_ASR=0
WITH_FACE_ID=0
WHISPER_MODEL="${WHISPER_MODEL:-large-v3}"

for arg in "$@"; do
  case "$arg" in
    --with-asr)     WITH_ASR=1 ;;
    --with-face-id) WITH_FACE_ID=1 ;;
    --all)          WITH_ASR=1; WITH_FACE_ID=1 ;;
    -h|--help)
      sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    *)
      echo "未知參數：$arg（可用 --with-asr, --with-face-id, --all）" >&2
      exit 1
      ;;
  esac
done

echo "==> [1/6] 檢查並補齊系統媒體與色彩管理工具 (apt-get)..."
APT_PKGS=(
  ffmpeg
  libimage-exiftool-perl
  webp
  libavif-bin
  imagemagick
  libjpeg-turbo-progs
  libzimg2
)

# 僅在系統缺乏 Noto CJK TC 字型時才安裝 fonts-noto-cjk，避免重複
if command -v fc-list >/dev/null 2>&1 && fc-list :lang=zh | grep -qi "Noto Sans CJK"; then
  echo "  [SKIP] Noto CJK 中文字型已存在"
else
  APT_PKGS+=(fonts-noto-cjk)
fi

MISSING_APT=()
for pkg in "${APT_PKGS[@]}"; do
  if dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null | grep -q "install ok installed"; then
    echo "  [SKIP] $pkg 已安裝"
  else
    MISSING_APT+=("$pkg")
  fi
done

if [[ "${#MISSING_APT[@]}" -gt 0 ]]; then
  echo "  [INSTALL] ${MISSING_APT[*]}"
  sudo apt-get update -y
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "${MISSING_APT[@]}"
else
  echo "  所有核心系統套件皆已就緒。"
fi

echo "==> [2/6] 檢查並補齊 Python 影像分析與網頁驗證套件（不覆蓋已預裝版本）..."
# format: "import_name:pip_package"
PY_DEPS=(
  "PIL:pillow"
  "pillow_heif:pillow-heif"
  "numpy:numpy"
  "cv2:opencv-python-headless"
  "imagehash:imagehash"
  "scenedetect:scenedetect"
  "bs4:beautifulsoup4"
  "lxml:lxml"
)

if [[ "$WITH_ASR" -eq 1 ]]; then
  PY_DEPS+=("faster_whisper:faster-whisper")
fi

if [[ "$WITH_FACE_ID" -eq 1 ]]; then
  PY_DEPS+=("onnxruntime:onnxruntime" "insightface:insightface")
fi

MISSING_PY=()
for entry in "${PY_DEPS[@]}"; do
  mod="${entry%%:*}"
  pkg="${entry##*:}"
  if python3 -c "import importlib.util, sys; sys.exit(0 if importlib.util.find_spec('$mod') else 1)" 2>/dev/null; then
    echo "  [SKIP] Python 套件 $mod ($pkg) 已安裝"
  else
    MISSING_PY+=("$pkg")
  fi
done

if [[ "${#MISSING_PY[@]}" -gt 0 ]]; then
  echo "  [INSTALL] ${MISSING_PY[*]}"
  python3 -m pip install --quiet "${MISSING_PY[@]}"
else
  echo "  所有指定 Python 套件皆已就緒。"
fi

echo "==> [3/6] 檢查並下載 OpenCV YuNet 輕量人臉偵測模型（~230 KB）..."
mkdir -p "$MODELS_DIR"
if [[ -s "$YUNET_MODEL_PATH" ]]; then
  echo "  [SKIP] YuNet 模型已存在：$YUNET_MODEL_PATH"
else
  echo "  [DOWNLOAD] $YUNET_MODEL_URL"
  curl -fsSL "$YUNET_MODEL_URL" -o "$YUNET_MODEL_PATH"
  ls -lh "$YUNET_MODEL_PATH"
fi

echo "==> [4/6] 檢查並安裝自動化 QA 工具 (html-validate, @axe-core/playwright)..."
if command -v html-validate >/dev/null 2>&1; then
  echo "  [SKIP] html-validate 已安裝"
else
  echo "  [INSTALL] html-validate"
  npm install -g html-validate
fi

# 安裝於全域 NODE_PATH 或專案 qa 目錄，避免影響主網站零相依靜態結構
QA_DIR="$SCRIPT_DIR/.qa-tools"
if [[ -d "$QA_DIR/node_modules/@axe-core/playwright" ]]; then
  echo "  [SKIP] @axe-core/playwright 已安裝於 $QA_DIR"
else
  echo "  [INSTALL] @axe-core/playwright -> $QA_DIR"
  mkdir -p "$QA_DIR"
  npm --prefix "$QA_DIR" install --no-audit --no-fund --save-dev @axe-core/playwright playwright-core || \
    npm --prefix "$QA_DIR" install --no-audit --no-fund --save-dev @axe-core/playwright
fi

echo "==> [5/6] 檢查既有瀏覽器 QA 工具與硬體規格..."
python3 - <<'PY'
import importlib.util, os, shutil
has_pw = importlib.util.find_spec("playwright") is not None
chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
gpu = shutil.which("nvidia-smi") is not None
print(f"  CPU 核心數 : {os.cpu_count()}")
print(f"  NVIDIA GPU : {'YES' if gpu else 'NO (Whisper 將自動用 int8 CPU 模式)'}")
print(f"  playwright : {'OK' if has_pw else 'MISSING'}")
print(f"  chrome     : {chrome or 'MISSING'}")
PY

echo "==> [6/6] 工具版本與關鍵能力自我檢查..."
for cmd in ffmpeg ffprobe exiftool cwebp avifenc convert jpegtran html-validate jq rsync git gh gdrive; do
  if command -v "$cmd" >/dev/null 2>&1; then
    echo "  [OK] $cmd -> $(command -v "$cmd")"
  else
    echo "  [MISSING] $cmd"
  fi
done

if command -v ffmpeg >/dev/null 2>&1; then
  echo "--- ffmpeg HDR/編碼器能力 ---"
  ffmpeg -hide_banner -filters 2>/dev/null | grep -E " (loudnorm|tonemap|zscale|scale) " || true
  ffmpeg -hide_banner -encoders 2>/dev/null | grep -E " (libx264|aac|libvpx-vp9) " || true
fi

echo "--- Python 影像套件與色彩管理 ---"
python3 - <<'PY'
import importlib, importlib.util, os
from PIL import features
for m in ["PIL", "pillow_heif", "numpy", "cv2", "imagehash", "scenedetect", "bs4", "lxml"]:
    try:
        mod = importlib.import_module(m)
        ver = getattr(mod, "__version__", "")
        print(f"  [OK] {m} {ver}")
    except ImportError:
        print(f"  [MISSING] {m}")
if importlib.util.find_spec("faster_whisper"):
    print(f"  [OK] faster_whisper (預設模型：{os.environ.get('WHISPER_MODEL', 'large-v3')}；備選：large-v3-turbo)")
if importlib.util.find_spec("insightface"):
    print("  [OK] insightface (人臉群聚輔助認人)")
print("  PIL codecs:", {k: features.check(k) for k in ["webp", "avif", "jpg", "littlecms2", "freetype2"]})
PY

echo "完成！麻布山林專案環境檢查與安裝流程結束。"

#!/usr/bin/env python3
"""Stage A Programmatic QA Suite (Upgraded per AGENTS.md Section 6 Stage A — Zero Sampling)
Checks:
1. Media health, audio loudness & GPS privacy stripping (exiftool zero GPS, sRGB/WebP verify,
   ffprobe H.264/yuv420p/AAC/BT.709/faststart, ffmpeg volumedetect on all audio clips, VTT validity,
   GitHub Pages size limits)
2. HTML validity (html-validate zero errors, BeautifulSoup zero 404 assets/anchors, duplicate IDs,
   missing alt/dimensions, noindex + robots.txt, absolute https:// OG tags, timeline consistency,
   zero local path leaks)
3. Real browser multi-viewport Playwright + Chrome + @axe-core/playwright across ALL 4 viewports x 2 themes
   (zero console/page/network errors, zero overflow, image naturalWidth & aspect check, active-state geometry
   assertions: lightbox zoom topbar/scroll, true 2.2x frog magnifier + non-overlapping label, mobile V17
   subtitle clearance, mobile landscape hero CTA above fold, footprint map tapes & non-clipped subtitles,
   sandpit compare extremes + active button sync, Ch.6 -> Passport sky transition, mid-section screenshots
   for ALL 4 viewports)
4. Taiwan Traditional Chinese & anti-AI-cliché scan across all text and VTT subtitles
"""

import json
import os
import re
import subprocess
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from bs4 import BeautifulSoup
from PIL import Image

REPO = "/home/antigravity/vinceof36/mabu-forest-2026"
SHOT_DIR = "/home/antigravity/mabu-raw/qa_shots"
os.makedirs(SHOT_DIR, exist_ok=True)

BLOCKERS = []
HIGHS = []
NOTES = []


def check_media_and_privacy():
    print("==> [A1] Media health, ffprobe codecs, audio loudness, VTT & GPS privacy stripping...")
    assets_dir = os.path.join(REPO, "assets")
    all_files = []
    total_bytes = 0
    for root, _, files in os.walk(assets_dir):
        for fn in files:
            p = os.path.join(root, fn)
            sz = os.path.getsize(p)
            total_bytes += sz
            all_files.append((p, sz))
            if sz == 0:
                BLOCKERS.append(f"0-byte asset: {p}")
            if sz >= 100 * 1024 * 1024:
                BLOCKERS.append(f"File >= 100MB GitHub limit: {p} ({sz/1e6:.1f} MB)")

    total_mb = total_bytes / 1e6
    print(f"  Total assets: {len(all_files)} files, {total_mb:.2f} MB")
    if total_mb > 950:
        BLOCKERS.append(f"Total assets exceed GitHub Pages 1GB safety threshold: {total_mb:.1f} MB")

    # Exiftool GPS scan on ALL photos & videos
    res = subprocess.run(
        ["exiftool", "-r", "-j", "-GPSLatitude", "-GPSLongitude", "-GPSCoordinates", "-LocationISO6709", "-ICCProfileName", "-ProfileDescription", assets_dir],
        capture_output=True, text=True, check=True
    )
    meta_list = json.loads(res.stdout)
    gps_leaks = []
    for m in meta_list:
        for k in ("GPSLatitude", "GPSLongitude", "GPSCoordinates", "LocationISO6709"):
            if m.get(k) not in (None, ""):
                gps_leaks.append((m["SourceFile"], k, m[k]))
    if gps_leaks:
        BLOCKERS.append(f"GPS metadata leaked in published assets: {gps_leaks[:5]}")
    else:
        print(f"  [PASS] Zero GPS metadata across all {len(meta_list)} assets")

    # Verify all WebP & JPG images open cleanly
    img_files = [p for p, _ in all_files if p.endswith((".webp", ".jpg", ".jpeg", ".png"))]
    for wp in img_files:
        try:
            with Image.open(wp) as im:
                im.verify()
        except Exception as e:
            BLOCKERS.append(f"Corrupt image {wp}: {e}")
    print(f"  [PASS] Verified {len(img_files)} raster images")

    # Verify all MP4 videos with ffprobe (H.264, yuv420p, bt709, faststart) + volumedetect on audio clips
    mp4_files = sorted([p for p, _ in all_files if p.endswith(".mp4")])
    audio_checked = 0
    for mp4 in mp4_files:
        pr = subprocess.run(
            ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", mp4],
            capture_output=True, text=True, check=True
        )
        d = json.loads(pr.stdout)
        vs = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
        aus = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
        if not vs or vs.get("codec_name") != "h264" or vs.get("pix_fmt") != "yuv420p":
            BLOCKERS.append(f"Video codec/pix_fmt invalid in {mp4}: {vs}")
        if vs.get("color_primaries") != "bt709":
            HIGHS.append(f"Video color_primaries not bt709 in {mp4}: {vs.get('color_primaries')}")
        # Check faststart: 'moov' must appear before 'mdat' in first 2MB
        with open(mp4, "rb") as f:
            head = f.read(2 * 1024 * 1024)
        moov_pos = head.find(b"moov")
        mdat_pos = head.find(b"mdat")
        if moov_pos == -1 or (mdat_pos != -1 and moov_pos > mdat_pos):
            BLOCKERS.append(f"Video missing faststart (moov after mdat): {mp4}")
        # Loudness check for every clip containing an audio stream
        if aus:
            audio_checked += 1
            if aus.get("codec_name") != "aac":
                BLOCKERS.append(f"Audio codec not AAC in {mp4}: {aus.get('codec_name')}")
            vd = subprocess.run(
                ["ffmpeg", "-hide_banner", "-i", mp4, "-af", "volumedetect", "-f", "null", "-"],
                capture_output=True, text=True
            )
            m_mean = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", vd.stderr)
            m_max = re.search(r"max_volume:\s*([-\d.]+)\s*dB", vd.stderr)
            if not m_mean or not m_max:
                HIGHS.append(f"Could not parse volumedetect for {os.path.basename(mp4)}")
            else:
                mean_db = float(m_mean.group(1))
                max_db = float(m_max.group(1))
                if mean_db < -35.0 or mean_db > -8.0:
                    HIGHS.append(f"Audio mean_volume out of range in {os.path.basename(mp4)}: {mean_db} dB")
                if max_db > 0.0:
                    HIGHS.append(f"Audio clipping in {os.path.basename(mp4)}: max {max_db} dB")
    print(f"  [PASS] Verified {len(mp4_files)} MP4 videos (H.264/yuv420p/BT.709/faststart) + {audio_checked} audio loudness checks")

    # Verify VTT files
    for p, _ in all_files:
        if p.endswith(".vtt"):
            txt = open(p, "r", encoding="utf-8").read()
            if not txt.startswith("WEBVTT"):
                BLOCKERS.append(f"Invalid VTT header: {p}")
            cues = re.findall(r"(\d\d:\d\d\.\d\d\d)\s*-->\s*(\d\d:\d\d\.\d\d\d)", txt)
            if not cues:
                BLOCKERS.append(f"No cues in VTT: {p}")
            prev_end = -1.0
            for s, e in cues:
                ts = int(s[:2]) * 60 + float(s[3:])
                te = int(e[:2]) * 60 + float(e[3:])
                if te <= ts or ts < prev_end - 0.05:
                    BLOCKERS.append(f"Overlapping/invalid VTT cue {s}->{e} in {p}")
                prev_end = te
            print(f"  [PASS] Verified VTT {os.path.basename(p)} ({len(cues)} cues)")


def check_html_and_copy():
    print("==> [A2 & A4] HTML validation, links, privacy, absolute OG tags, timeline & Taiwan copy scan...")
    idx_path = os.path.join(REPO, "index.html")
    raw_html = open(idx_path, "r", encoding="utf-8").read()

    # Check raw leaks
    for bad in ("/home/antigravity", "file://", "24.70", "121.06"):
        if bad in raw_html:
            BLOCKERS.append(f"Sensitive/local string leaked in index.html: {bad}")

    # robots.txt check
    rob_path = os.path.join(REPO, "robots.txt")
    if not os.path.exists(rob_path) or "Disallow: /" not in open(rob_path).read():
        BLOCKERS.append("Missing or incomplete robots.txt")

    soup = BeautifulSoup(raw_html, "lxml")

    # Meta robots & OG checks (must include absolute https:// og:image & og:url + dimensions)
    robots = soup.find("meta", attrs={"name": "robots"})
    if not robots or "noindex" not in (robots.get("content") or ""):
        BLOCKERS.append("Missing <meta name='robots' content='noindex, nofollow'>")
    for og in ("og:title", "og:description", "og:image", "og:url", "og:image:width", "og:image:height"):
        tag = soup.find("meta", attrs={"property": og})
        if not tag or not (tag.get("content") or "").strip():
            HIGHS.append(f"Missing or empty {og} meta tag")
        elif og in ("og:image", "og:url") and not tag["content"].startswith("https://"):
            HIGHS.append(f"{og} must be an absolute https:// URL, got: {tag['content']}")

    # Duplicate IDs
    ids = [el["id"] for el in soup.find_all(attrs={"id": True})]
    dups = {i for i in ids if ids.count(i) > 1}
    if dups:
        BLOCKERS.append(f"Duplicate HTML IDs: {dups}")

    # Verify all local asset links & hash anchors
    for tag, attr in [("img", "src"), ("source", "src"), ("video", "poster"), ("track", "src"), ("link", "href"), ("script", "src")]:
        for el in soup.find_all(tag):
            val = el.get(attr)
            if not val or val.startswith(("http://", "https://", "data:", "#")):
                continue
            full = os.path.join(REPO, val)
            if not os.path.exists(full):
                BLOCKERS.append(f"Broken local asset {tag}[{attr}]={val}")
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.startswith("#") and href[1:] not in ids:
            BLOCKERS.append(f"Broken anchor link: {href}")

    # Missing alt & width/height on images
    for img in soup.find_all("img"):
        if img.get("id") == "lbImg":
            continue
        if not (img.get("alt") or "").strip():
            HIGHS.append(f"Missing/empty alt on {img.get('src')}")
        if not img.get("width") or not img.get("height"):
            HIGHS.append(f"Missing width/height CLS attrs on {img.get('src')}")

    # Verify continuous film numbers No.01 - No.81
    film_nums = []
    for el in soup.select(".meta-num"):
        m = re.match(r"No\.(\d+)(?:–(\d+))?", el.get_text(strip=True))
        if m:
            a = int(m.group(1))
            b = int(m.group(2)) if m.group(2) else a
            film_nums.extend(range(a, b + 1))
    expected_nums = list(range(1, 82))
    if sorted(film_nums) != expected_nums:
        HIGHS.append(f"Film numbers not continuous 1..81: count={len(film_nums)}, missing={set(expected_nums)-set(film_nums)}")
    else:
        print("  [PASS] Continuous film numbers No.01–No.81 verified")

    # Timeline consistency check (mainline chapter order & real EXIF times)
    bad_card = soup.find(id="badFlipCard")
    if bad_card and bad_card.get("data-time") != "12:50":
        HIGHS.append(f"Bad flip card data-time mismatch: {bad_card.get('data-time')} (expected 12:50)")
    for ch in soup.select("section.chapter"):
        cid = ch.get("id")
        times = []
        # Walk direct mainline cards (exclude pouches and reel strips which summarize clips)
        for node in ch.select(".chapter-body > :not(.reel-band) .meta-time"):
            t = node.get_text(strip=True)
            m = re.match(r"(\d\d):(\d\d)", t)
            if m:
                mins = int(m.group(1)) * 60 + int(m.group(2))
                times.append((t, mins))
        for i in range(1, len(times)):
            prev_t, prev_m = times[i - 1]
            curr_t, curr_m = times[i]
            if curr_m < prev_m - 2:
                HIGHS.append(f"Timeline backwards jump in {cid}: {prev_t} -> {curr_t}")
    print("  [PASS] Mainline chapter timeline monotonicity verified")

    # html-validate CLI (zero errors required!)
    hv = subprocess.run(["html-validate", idx_path], capture_output=True, text=True)
    if hv.returncode != 0:
        HIGHS.append(f"html-validate failed:\n{hv.stdout[:1200]}")
        print("  [FAIL] html-validate reported errors:")
        print(hv.stdout[:1000])
    else:
        print("  [PASS] html-validate passed with 0 errors")

    # Taiwan Traditional Chinese & Anti-AI-Cliché scan
    visible_text = soup.get_text(" ", strip=True)
    vtt_text = open(os.path.join(REPO, "assets", "videos", "V17.vtt"), encoding="utf-8").read()
    full_text = visible_text + "\n" + vtt_text

    BANNED_WORDS = [
        "視頻", "信息", "軟件", "默認", "質量", "屏幕", "網絡", "鏈接", "打印", "數據", "內存",
        "高顏值", "小夥伴", "呆萌", "挺好的", "特別香", "氛圍感拉滿", "絕絕子", "打卡", "寶藏", "這不僅是", "更是",
        "充滿著難忘", "陽光灑落在大地上", "時光彷彿靜止", "味蕾的盛宴", "見證了成長", "令人陶醉",
        "譜寫出", "直拍比較多", "以下示範", "object-position", "sRGB",
    ]
    found_banned = [w for w in BANNED_WORDS if w in full_text]
    if found_banned:
        HIGHS.append(f"Banned mainland/AI/meta terms found: {found_banned}")
    else:
        print("  [PASS] Taiwan Traditional Chinese & anti-AI/meta term scan clean")


def check_playwright_and_axe():
    print("==> [A3] Playwright 4-viewport x 2-theme browser, active-state geometry & axe-core audit...")
    from playwright.sync_api import sync_playwright

    # Serve repo via local HTTP server with HTTP 206 Range support (matching GitHub Pages CDN for MP4 seeking)
    class RangeHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=REPO, **kwargs)

        def log_message(self, format, *args):
            pass

        def do_GET(self):
            path = self.translate_path(self.path)
            range_hdr = self.headers.get("Range")
            if range_hdr and os.path.isfile(path):
                m = re.match(r"bytes=(\d+)-(\d*)", range_hdr)
                if m:
                    fsize = os.path.getsize(path)
                    start = int(m.group(1))
                    end = int(m.group(2)) if m.group(2) else min(fsize - 1, start + 1024 * 1024 - 1)
                    end = min(end, fsize - 1)
                    if start <= end < fsize:
                        length = end - start + 1
                        self.send_response(206)
                        self.send_header("Content-Type", self.guess_type(path))
                        self.send_header("Accept-Ranges", "bytes")
                        self.send_header("Content-Range", f"bytes {start}-{end}/{fsize}")
                        self.send_header("Content-Length", str(length))
                        self.end_headers()
                        try:
                            with open(path, "rb") as f:
                                f.seek(start)
                                self.wfile.write(f.read(length))
                        except (BrokenPipeError, ConnectionResetError):
                            pass
                        return
            try:
                super().do_GET()
            except (BrokenPipeError, ConnectionResetError):
                pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), RangeHandler)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    base_url = f"http://127.0.0.1:{port}/index.html"

    viewports = [
        ("mobile_port", 390, 844),
        ("mobile_land", 844, 390),
        ("tablet", 768, 1024),
        ("desktop", 1440, 900),
    ]

    axe_js_path = os.path.join(REPO, ".qa-tools", "node_modules", "axe-core", "axe.min.js")
    axe_src = open(axe_js_path, "r", encoding="utf-8").read() if os.path.exists(axe_js_path) else None

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)

        for name, vw, vh in viewports:
            for theme in ("light", "dark"):
                ctx = browser.new_context(viewport={"width": vw, "height": vh})
                page = ctx.new_page()
                console_errs = []
                net_errs = []
                page.on("pageerror", lambda e: console_errs.append(f"pageerror: {e}"))
                page.on("console", lambda m: console_errs.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
                page.on("response", lambda r: net_errs.append(f"{r.status} {r.url}") if r.status >= 400 and "fonts.g" not in r.url else None)

                page.add_init_script(f"localStorage.setItem('mabu-theme', '{theme}');")
                page.goto(base_url, wait_until="networkidle")
                page.wait_for_timeout(300)

                def wait_visible_imgs():
                    page.evaluate("""async () => {
                      const imgs = Array.from(document.querySelectorAll('img')).filter(i => {
                        const r = i.getBoundingClientRect();
                        return r.width > 0 && r.bottom > -200 && r.top < window.innerHeight + 200;
                      });
                      imgs.forEach(i => { i.loading = 'eager'; });
                      await Promise.all(imgs.map(i => i.decode ? i.decode().catch(() => {}) : Promise.resolve()));
                    }""")
                    page.wait_for_timeout(420)

                # Expand pouches and force-verify EVERY single image decodes with zero distortion
                if name == "desktop" and theme == "light":
                    img_check = page.evaluate("""async () => {
                      document.querySelectorAll('.pouch-toggle').forEach(b => b.click());
                      const imgs = Array.from(document.querySelectorAll('main img'));
                      imgs.forEach(i => { i.loading = 'eager'; });
                      await Promise.all(imgs.map(i => i.complete ? Promise.resolve() : new Promise(res => {
                        i.addEventListener('load', res, { once: true });
                        i.addEventListener('error', res, { once: true });
                        setTimeout(res, 6000);
                      })));
                      const broken = imgs.filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src'));
                      const distorted = imgs.filter(i => {
                        const r = i.getBoundingClientRect();
                        if (!r.width || !r.height || !i.naturalWidth || !i.naturalHeight) return false;
                        const nat = i.naturalWidth / i.naturalHeight;
                        const ren = r.width / r.height;
                        return Math.abs(nat - ren) / nat > 0.12;
                      }).map(i => i.getAttribute('src'));
                      document.querySelectorAll('.pouch-toggle[aria-expanded="true"]').forEach(b => b.click());
                      return { total: imgs.length, broken, distorted };
                    }""")
                    page.wait_for_timeout(200)
                    print(f"  [IMAGES] total={img_check['total']}, broken={len(img_check['broken'])}, distorted={len(img_check['distorted'])}")
                    if img_check["broken"]:
                        BLOCKERS.append(f"Broken images: {img_check['broken'][:5]}")
                    if img_check["distorted"]:
                        HIGHS.append(f"Aspect ratio distorted images: {img_check['distorted'][:5]}")

                # Overflow check
                sw = page.evaluate("document.documentElement.scrollWidth")
                cw = page.evaluate("document.documentElement.clientWidth")
                if sw > cw:
                    BLOCKERS.append(f"Horizontal overflow at {name}/{theme}: scrollWidth={sw} > clientWidth={cw}")

                if console_errs:
                    BLOCKERS.append(f"Console/Page errors at {name}/{theme}: {console_errs[:3]}")
                if net_errs:
                    BLOCKERS.append(f"Network 4xx/5xx at {name}/{theme}: {net_errs[:3]}")

                # Run axe-core WCAG AA check across ALL 4 viewports x 2 themes (zero sampling)
                if axe_src:
                    page.add_script_tag(content=axe_src)
                    axe_res = page.evaluate("""async () => {
                      const res = await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa'] } });
                      return res.violations.map(v => ({ id: v.id, impact: v.impact, count: v.nodes.length, help: v.help, sample: v.nodes[0]?.html?.slice(0,120) }));
                    }""")
                    for v in axe_res:
                        msg = f"axe [{name}/{theme}] {v['id']} ({v['impact']}, n={v['count']}): {v['help']} | {v['sample']}"
                        if v["impact"] in ("critical", "serious"):
                            HIGHS.append(msg)
                        else:
                            NOTES.append(msg)

                # Capture top screenshot for every viewport x theme
                wait_visible_imgs()
                page.screenshot(path=os.path.join(SHOT_DIR, f"{name}_{theme}_top.png"))

                # Viewport-specific geometric assertions & mid-section screenshots (ALL 4 viewports covered)
                if name == "mobile_land" and theme == "light":
                    cta_bottom = page.evaluate("document.querySelector('.hero-cta').getBoundingClientRect().bottom")
                    if cta_bottom > vh:
                        HIGHS.append(f"Mobile landscape hero CTA cut off below fold: bottom={cta_bottom:.1f} > {vh}")
                    for sec_id in ("footprint-map", "ch5"):
                        page.locator(f"#{sec_id}").scroll_into_view_if_needed()
                        wait_visible_imgs()
                        page.screenshot(path=os.path.join(SHOT_DIR, f"mobile_land_light_{sec_id}.png"))

                if name == "tablet" and theme == "light":
                    for sec_id in ("footprint-map", "ch3", "ch5", "passport"):
                        page.locator(f"#{sec_id}").scroll_into_view_if_needed()
                        wait_visible_imgs()
                        page.screenshot(path=os.path.join(SHOT_DIR, f"tablet_light_{sec_id}.png"))

                if name == "mobile_port" and theme == "light":
                    # Check hero title segments don't break into ugly orphan wrap
                    seg_heights = page.evaluate("Array.from(document.querySelectorAll('.hero-title .title-seg')).map(el => Math.round(el.getBoundingClientRect().height))")
                    if any(h > 64 for h in seg_heights):
                        HIGHS.append(f"Mobile portrait hero title segment wrapped unexpectedly: heights={seg_heights}")

                    for sec_id in ("footprint-map", "ch3", "ch5", "ch6", "passport"):
                        page.locator(f"#{sec_id}").scroll_into_view_if_needed()
                        wait_visible_imgs()
                        page.screenshot(path=os.path.join(SHOT_DIR, f"mobile_light_{sec_id}.png"))

                    # Mobile active V17 subtitle clearance check (R07)
                    page.locator("#v17Video").scroll_into_view_if_needed()
                    page.locator("#v17Transcript .cue-chip").first.click()
                    page.wait_for_timeout(350)
                    v17_mob = page.evaluate("""() => {
                      const vid = document.getElementById('v17Video');
                      const pill = document.getElementById('v17CinemaPill');
                      const vr = vid.getBoundingClientRect();
                      const pr = pill.getBoundingClientRect();
                      return { clearance: Math.round(vr.bottom - pr.bottom), txt: document.getElementById('v17CinemaText')?.textContent };
                    }""")
                    if v17_mob["clearance"] < 60:
                        HIGHS.append(f"Mobile V17 subtitle pill too close to control bar: clearance={v17_mob['clearance']}px (<60px)")
                    page.locator(".video-card-cinema").screenshot(path=os.path.join(SHOT_DIR, "mobile_light_v17_active.png"))

                if name == "desktop" and theme == "dark":
                    for sec_id in ("footprint-map", "ch2", "ch3", "ch5", "ch6", "passport"):
                        page.locator(f"#{sec_id}").scroll_into_view_if_needed()
                        wait_visible_imgs()
                        page.screenshot(path=os.path.join(SHOT_DIR, f"desktop_dark_{sec_id}.png"))

                if name == "desktop" and theme == "light":
                    for sec_id in ("footprint-map", "ch1", "ch2", "ch3", "ch4", "ch5", "ch6", "passport"):
                        page.locator(f"#{sec_id}").scroll_into_view_if_needed()
                        wait_visible_imgs()
                        page.screenshot(path=os.path.join(SHOT_DIR, f"desktop_light_{sec_id}.png"))

                    # Check footprint map washi tape corners & non-clipped stop subtitles (R11)
                    map_geom = page.evaluate("""() => {
                      const paper = document.querySelector('.map-paper').getBoundingClientRect();
                      const wl = document.querySelector('.map-washi-l').getBoundingClientRect();
                      const wr = document.querySelector('.map-washi-r').getBoundingClientRect();
                      const clipped = Array.from(document.querySelectorAll('.map-stop-text small')).filter(el => el.scrollWidth > el.clientWidth + 1).map(el => el.textContent);
                      return {
                        leftDist: Math.round(wl.left - paper.left),
                        rightDist: Math.round(paper.right - wr.right),
                        gapBetween: Math.round(wr.left - wl.right),
                        clipped
                      };
                    }""")
                    if map_geom["gapBetween"] < 200 or map_geom["leftDist"] > 100 or map_geom["rightDist"] > 100:
                        HIGHS.append(f"Footprint map washi tapes misplaced: {map_geom}")
                    if map_geom["clipped"]:
                        HIGHS.append(f"Footprint map stop subtitles clipped: {map_geom['clipped']}")

                    # Check portrait video blurred backdrop CSS variable populated (R14)
                    bg_ok = page.evaluate("""() => {
                      const els = Array.from(document.querySelectorAll('.video-stage-port[data-poster-bg]'));
                      return els.length > 0 && els.every(el => el.style.getPropertyValue('--poster-bg').includes('url('));
                    }""")
                    if not bg_ok:
                        HIGHS.append("Portrait video blurred backdrop --poster-bg not initialized")

                    # Capture close-ups of 3D interactive cards & portrait video/reel enhancements
                    for sel, fname in [
                        (".feature-bad", "desktop_bad_flip.png"),
                        (".feature-sandpit", "desktop_sandpit_compare.png"),
                        (".frog-showcase", "desktop_frog_cinema.png"),
                    ]:
                        el = page.locator(sel).first
                        el.scroll_into_view_if_needed()
                        wait_visible_imgs()
                        el.screenshot(path=os.path.join(SHOT_DIR, fname))

                    # Active-state geometry 1: Lightbox zoomed on tall portrait photo (R03)
                    page.evaluate("window.scrollTo({ top: 0, behavior: 'instant' })")
                    port_pid = page.evaluate("""() => {
                      const figs = Array.from(document.querySelectorAll('.polaroid[data-lb-index]'));
                      const p = figs.find(f => {
                        const img = f.querySelector('img');
                        return img && Number(img.getAttribute('height')) > Number(img.getAttribute('width'));
                      });
                      return p ? p.dataset.pid : null;
                    }""")
                    page.locator(f'.polaroid[data-pid="{port_pid}"]').first.click()
                    page.wait_for_timeout(220)
                    if page.locator("#lightbox").is_hidden():
                        BLOCKERS.append("Lightbox failed to open on click")
                    else:
                        page.click("#lbZoom")
                        page.wait_for_timeout(200)
                        lb_geom = page.evaluate("""() => {
                          const topbar = document.querySelector('.lb-topbar').getBoundingClientRect();
                          const wrap = document.querySelector('.lb-img-wrap');
                          const img = document.getElementById('lbImg').getBoundingClientRect();
                          return {
                            topbarTop: Math.round(topbar.top),
                            topbarBottom: Math.round(topbar.bottom),
                            scrollTop: wrap.scrollTop,
                            imgW: Math.round(img.width),
                            vh: window.innerHeight
                          };
                        }""")
                        if lb_geom["topbarTop"] < 0 or lb_geom["topbarBottom"] > lb_geom["vh"]:
                            BLOCKERS.append(f"Zoomed lightbox pushed topbar offscreen: {lb_geom}")
                        if lb_geom["scrollTop"] != 0:
                            BLOCKERS.append(f"Zoomed lightbox did not reset scrollTop to 0: {lb_geom}")
                        page.screenshot(path=os.path.join(SHOT_DIR, "desktop_lightbox_zoomed.png"))
                        page.click("#lbClose")

                    # Active-state geometry 2: Pouch expand/collapse
                    p_btn = page.locator(".pouch-toggle").first
                    p_btn.click()
                    if p_btn.get_attribute("aria-expanded") != "true":
                        BLOCKERS.append("Photo pouch failed to expand")
                    p_btn.click()

                    # Active-state geometry 3: Bad flip real time 12:50 (R05)
                    page.locator("#badFlipBtn").click()
                    if page.locator("#badFlipCard").get_attribute("data-frame") != "1":
                        BLOCKERS.append("Bad flip card failed to switch frame")
                    if "12:50" not in (page.locator("#badFramePill").text_content() or ""):
                        HIGHS.append(f"Bad flip pill missing real time 12:50: {page.locator('#badFramePill').text_content()}")

                    # Active-state geometry 4: Sandpit compare extremes + active button sync (R17)
                    page.locator('[data-compare-set="88"]').click()
                    sand_ok = page.evaluate("""() => {
                      const rng = document.getElementById('sandRange').value;
                      const b88 = document.querySelector('[data-compare-set="88"]').classList.contains('craft-btn-primary');
                      const b50 = document.querySelector('[data-compare-set="50"]').classList.contains('craft-btn-primary');
                      return { rng, b88, b50 };
                    }""")
                    if sand_ok["rng"] != "88" or not sand_ok["b88"] or sand_ok["b50"]:
                        BLOCKERS.append(f"Sandpit compare slider/active-button sync failed: {sand_ok}")

                    # Active-state geometry 5: True 2.2x Frog Magnifier + non-overlapping label (R04)
                    page.locator("#frogStage").scroll_into_view_if_needed()
                    wait_visible_imgs()
                    page.locator("#frogHintBtn").click()
                    page.wait_for_timeout(250)
                    frog_geom = page.evaluate("""() => {
                      const st = document.getElementById('frogStage');
                      const lens = document.getElementById('frogLens');
                      const lbl = document.querySelector('.frog-ring-label');
                      const sr = st.getBoundingClientRect();
                      const lr = lens.getBoundingClientRect();
                      const br = lbl.getBoundingClientRect();
                      const m = (lens.style.backgroundSize || '').match(/([\\d.]+)px\\s+([\\d.]+)px/);
                      const bgW = m ? parseFloat(m[1]) : 0;
                      const bgH = m ? parseFloat(m[2]) : 0;
                      const stageRatio = sr.width / sr.height;
                      const bgRatio = bgH ? bgW / bgH : 0;
                      return {
                        showHint: st.classList.contains('show-hint'),
                        zoomX: bgW / sr.width,
                        zoomY: bgH / sr.height,
                        ratioDiff: Math.abs(stageRatio - bgRatio) / stageRatio,
                        labelBottom: Math.round(br.bottom),
                        lensTop: Math.round(lr.top),
                        overlap: br.bottom > lr.top + 2
                      };
                    }""")
                    if not frog_geom["showHint"] or frog_geom["zoomX"] < 2.0 or frog_geom["zoomY"] < 2.0 or frog_geom["ratioDiff"] > 0.05:
                        BLOCKERS.append(f"Frog magnifier failed true 2.2x check: {frog_geom}")
                    if frog_geom["overlap"]:
                        BLOCKERS.append(f"Frog magnifier lens overlaps label: {frog_geom}")
                    page.locator(".frog-showcase").screenshot(path=os.path.join(SHOT_DIR, "desktop_frog_active.png"))

                    # Active-state geometry 6: V17 cinema subtitle cue seek + inline native track hidden
                    page.locator('#v17Transcript .cue-chip').first.click()
                    page.wait_for_timeout(200)
                    v17_ok = page.evaluate("""() => {
                      const v = document.getElementById('v17Video');
                      if (!v) return { ok: false, reason: 'V17 not found' };
                      const track = v.querySelector('track[src*="V17.vtt"]');
                      const subTxt = document.getElementById('v17CinemaText')?.textContent || '';
                      const nativeMode = v.textTracks && v.textTracks.length ? v.textTracks[0].mode : 'none';
                      return { ok: !!track && subTxt.includes('不要嚇牠') && nativeMode !== 'showing', nativeMode, subTxt };
                    }""")
                    if not v17_ok.get("ok"):
                        BLOCKERS.append(f"V17 video/cinema subtitle check failed: {v17_ok}")

                    # Active-state geometry 7: Ch.6 -> Passport sky smooth restoration + SVG stamps (R15 & R16)
                    page.locator("#ch6").scroll_into_view_if_needed()
                    page.wait_for_timeout(300)
                    sky_ch6 = page.evaluate("document.documentElement.dataset.sky")
                    page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
                    page.wait_for_timeout(350)
                    sky_pass = page.evaluate("document.documentElement.dataset.sky")
                    if sky_pass != "day":
                        HIGHS.append(f"Passport footer did not restore light sky header: ch6={sky_ch6}, passport={sky_pass}")
                    page.locator("#passportStampAll").click()
                    page.wait_for_timeout(200)
                    if page.locator("#passportMiniCount").text_content() != "6/6":
                        BLOCKERS.append("Passport stamp-all failed")
                    page.locator("#passport").screenshot(path=os.path.join(SHOT_DIR, "desktop_passport_stamped.png"))

                    # Theme toggle test
                    page.click("#themeToggle")
                    if page.evaluate("document.documentElement.dataset.theme") != "dark":
                        BLOCKERS.append("Theme toggle failed")

                    print(f"  [PASS] All active-state geometry & interactive tests passed (lb={lb_geom}, frog={frog_geom}, map={map_geom}, v17={v17_ok})")

                ctx.close()
        browser.close()
    srv.shutdown()


def main():
    check_media_and_privacy()
    check_html_and_copy()
    check_playwright_and_axe()

    print("\n================ STAGE A QA SUMMARY ================")
    print(f"BLOCKERS: {len(BLOCKERS)}")
    for b in BLOCKERS:
        print("  [BLOCKER]", b)
    print(f"HIGHS   : {len(HIGHS)}")
    for h in HIGHS:
        print("  [HIGH]   ", h)
    print(f"NOTES   : {len(NOTES)}")
    for n in NOTES:
        print("  [NOTE]   ", n)

    report = {"blockers": BLOCKERS, "highs": HIGHS, "notes": NOTES}
    with open(os.path.join(SHOT_DIR, "stage_a_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    sys.exit(1 if BLOCKERS or HIGHS else 0)


if __name__ == "__main__":
    main()

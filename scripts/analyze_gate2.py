#!/usr/bin/env python3
"""Gate 2 full quality, burst, YuNet face, PySceneDetect video, and contact sheet analyzer."""

import concurrent.futures
import io
import json
import math
import os
import re
import subprocess
import time
from collections import Counter, defaultdict

import cv2
import imagehash
import numpy as np
from PIL import Image, ImageCms, ImageDraw, ImageFont, ImageOps

RAW_BASE = "/home/antigravity/mabu-raw"
EXIF_JSON = os.path.join(RAW_BASE, "exif_full.json")
OUT_DIR = os.path.join(RAW_BASE, "gate2")
PHOTO_SHEET_DIR = os.path.join(OUT_DIR, "photo_sheets")
VIDEO_SHEET_DIR = os.path.join(OUT_DIR, "video_sheets")
VIDEO_FRAME_DIR = os.path.join(OUT_DIR, "video_frames")
YUNET_PATH = "/home/antigravity/vinceof36/mabu-forest-2026/models/face_detection_yunet_2023mar.onnx"
SRGB_PROFILE = ImageCms.createProfile("sRGB")

FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def load_font(size: int):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except Exception:
        return ImageFont.load_default()


def open_oriented_srgb(path: str):
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    if "icc_profile" in img.info and img.info["icc_profile"]:
        try:
            src_prof = ImageCms.ImageCmsProfile(io.BytesIO(img.info["icc_profile"]))
            img = ImageCms.profileToProfile(img, src_prof, SRGB_PROFILE, outputMode="RGB")
        except Exception:
            img = img.convert("RGB")
    else:
        img = img.convert("RGB")
    return img


def analyze_single_photo(args):
    idx, rec = args
    img = open_oriented_srgb(rec["path"])
    ow, oh = img.size
    orient = "portrait" if oh > ow else "landscape"

    # Resize to max 960 for fast consistent sharpness, exposure, hash, YuNet
    work = img.copy()
    work.thumbnail((960, 960), Image.Resampling.LANCZOS)
    ww, wh = work.size
    arr_rgb = np.array(work)
    arr_bgr = cv2.cvtColor(arr_rgb, cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(arr_bgr, cv2.COLOR_BGR2GRAY)

    # Global sharpness (Laplacian variance)
    sharp_global = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    # Exposure stats
    mean_luma = float(gray.mean())
    pct_over = float((gray >= 250).mean() * 100.0)
    pct_under = float((gray <= 8).mean() * 100.0)
    # Color warmth proxy (mean R - mean B)
    warmth = float(arr_rgb[:, :, 0].mean() - arr_rgb[:, :, 2].mean())

    # Perceptual hash
    phash = str(imagehash.phash(work))
    dhash = str(imagehash.dhash(work))

    # YuNet face detection (one instance per call to stay thread-safe)
    faces = []
    try:
        det = cv2.FaceDetectorYN.create(YUNET_PATH, "", (ww, wh), score_threshold=0.58, nms_threshold=0.3, top_k=20)
        _, raw_faces = det.detect(arr_bgr)
        if raw_faces is not None:
            for row in raw_faces:
                x, y, w, h = float(row[0]), float(row[1]), float(row[2]), float(row[3])
                score = float(row[-1])
                x0, y0 = max(0, int(x)), max(0, int(y))
                x1, y1 = min(ww, int(x + w)), min(wh, int(y + h))
                face_sharp = float(cv2.Laplacian(gray[y0:y1, x0:x1], cv2.CV_64F).var()) if (x1 > x0 + 4 and y1 > y0 + 4) else sharp_global
                faces.append({
                    "x": round(x / ww, 4),
                    "y": round(y / wh, 4),
                    "w": round(w / ww, 4),
                    "h": round(h / wh, 4),
                    "score": round(score, 3),
                    "sharp": round(face_sharp, 1),
                })
    except Exception as e:
        faces = []

    # Recommended object-position Y% (protect highest major face)
    if faces:
        # Weight by face area; keep top face safe
        top_y = min(f["y"] for f in faces)
        center_y = sum((f["y"] + f["h"] * 0.45) * (f["w"] * f["h"]) for f in faces) / max(sum(f["w"] * f["h"] for f in faces), 1e-6)
        obj_y = max(12, min(85, int(round(center_y * 100))))
        best_face_sharp = max(f["sharp"] for f in faces)
    else:
        obj_y = 50
        best_face_sharp = None

    # Save 340px thumb for contact sheets (EXIF stripped)
    thumb = work.copy()
    thumb.thumbnail((340, 340), Image.Resampling.LANCZOS)
    thumb_dir = os.path.join(OUT_DIR, "thumbs")
    os.makedirs(thumb_dir, exist_ok=True)
    thumb_path = os.path.join(thumb_dir, f"P{idx:03d}.jpg")
    thumb.save(thumb_path, "JPEG", quality=82)

    return {
        "pid": f"P{idx:03d}",
        "index": idx,
        "source_key": rec["source_key"],
        "name": rec["name"],
        "path": rec["path"],
        "time_tw": rec["time_tw"],
        "size": rec["size"],
        "width": ow,
        "height": oh,
        "orient": orient,
        "icc": rec["icc"],
        "focal_35mm": rec["focal_35mm"],
        "fnum": rec["fnum"],
        "iso": rec["iso"],
        "shutter": rec["shutter"],
        "gps_lat": rec["gps_lat"],
        "gps_lon": rec["gps_lon"],
        "sharp_global": round(sharp_global, 1),
        "best_face_sharp": round(best_face_sharp, 1) if best_face_sharp is not None else None,
        "mean_luma": round(mean_luma, 1),
        "pct_over": round(pct_over, 2),
        "pct_under": round(pct_under, 2),
        "warmth": round(warmth, 1),
        "phash": phash,
        "dhash": dhash,
        "face_count": len(faces),
        "faces": faces,
        "obj_pos_y": obj_y,
        "thumb": thumb_path,
    }


def analyze_single_video(args):
    vidx, rec = args
    vid_id = f"V{vidx:02d}"
    path = rec["path"]

    # 1. ffprobe stream & audio info
    probe_cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", path
    ]
    pr = subprocess.run(probe_cmd, capture_output=True, text=True, check=True)
    pdata = json.loads(pr.stdout)
    vstream = next((s for s in pdata.get("streams", []) if s.get("codec_type") == "video"), {})
    astream = next((s for s in pdata.get("streams", []) if s.get("codec_type") == "audio"), None)
    dur = float(pdata.get("format", {}).get("duration") or rec.get("duration") or 0)
    w = int(vstream.get("width") or rec.get("width") or 0)
    h = int(vstream.get("height") or rec.get("height") or 0)
    rot = rec.get("rotation") or 0
    for sd in vstream.get("side_data_list", []):
        if "rotation" in sd:
            rot = abs(int(sd["rotation"]))
    disp_w, disp_h = (h, w) if rot in (90, 270) else (w, h)
    orient = "portrait" if disp_h > disp_w else "landscape"

    # 2. Audio loudness check via volumedetect (fast)
    mean_vol = max_vol = None
    if astream:
        acmd = ["ffmpeg", "-hide_banner", "-i", path, "-vn", "-af", "volumedetect", "-f", "null", "-"]
        ar = subprocess.run(acmd, capture_output=True, text=True)
        m1 = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", ar.stderr)
        m2 = re.search(r"max_volume:\s*([-\d.]+)\s*dB", ar.stderr)
        if m1: mean_vol = float(m1.group(1))
        if m2: max_vol = float(m2.group(1))

    # 3. PySceneDetect (lightweight adaptive scene check)
    scene_cuts = []
    try:
        from scenedetect import open_video, SceneManager
        from scenedetect.detectors import ContentDetector
        video = open_video(path)
        sm = SceneManager()
        sm.add_detector(ContentDetector(threshold=27.0))
        sm.detect_scenes(video, frame_skip=4)
        scenes = sm.get_scene_list()
        scene_cuts = [[round(s[0].get_seconds(), 2), round(s[1].get_seconds(), 2)] for s in scenes]
    except Exception:
        scene_cuts = []

    # 4. Extract 4 storyboard frames (10%, 35%, 65%, 88%) using ffmpeg auto-rotation
    os.makedirs(VIDEO_FRAME_DIR, exist_ok=True)
    fracs = [0.10, 0.35, 0.65, 0.88] if dur >= 3.5 else [0.15, 0.50, 0.85]
    frames = []
    best_frame_sharp = -1
    best_frame_t = 0.0
    for fi, fr in enumerate(fracs):
        ts = max(0.1, min(dur - 0.1, dur * fr))
        fpath = os.path.join(VIDEO_FRAME_DIR, f"{vid_id}_f{fi}.jpg")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-ss", f"{ts:.2f}", "-i", path,
            "-frames:v", "1", "-vf", "scale='min(420,iw)':-2", "-q:v", "4", fpath
        ], check=False)
        if os.path.exists(fpath) and os.path.getsize(fpath) > 0:
            im = cv2.imread(fpath, cv2.IMREAD_GRAYSCALE)
            sh = float(cv2.Laplacian(im, cv2.CV_64F).var()) if im is not None else 0.0
            frames.append({"t": round(ts, 1), "path": fpath, "sharp": round(sh, 1)})
            if sh > best_frame_sharp:
                best_frame_sharp = sh
                best_frame_t = round(ts, 1)

    return {
        "vid": vid_id,
        "index": vidx,
        "source_key": rec["source_key"],
        "name": rec["name"],
        "path": path,
        "time_tw": rec["time_tw"],
        "size_mb": round(rec["size"] / 1e6, 2),
        "duration": round(dur, 2),
        "width": disp_w,
        "height": disp_h,
        "orient": orient,
        "is_uuid6s": bool(re.match(r"^[0-9A-F]{8}-", rec["name"])),
        "color_primaries": vstream.get("color_primaries"),
        "color_transfer": vstream.get("color_transfer"),
        "pix_fmt": vstream.get("pix_fmt"),
        "has_audio": astream is not None,
        "mean_vol_db": mean_vol,
        "max_vol_db": max_vol,
        "scene_count": len(scene_cuts),
        "scenes": scene_cuts,
        "best_poster_t": best_frame_t,
        "best_poster_sharp": round(best_frame_sharp, 1),
        "frames": frames,
        "gps_lat": rec["gps_lat"],
        "gps_lon": rec["gps_lon"],
    }


def build_photo_contact_sheets(photos):
    os.makedirs(PHOTO_SHEET_DIR, exist_ok=True)
    cols, rows = 5, 5  # 25 photos per sheet -> 14 sheets for 330 photos
    per_sheet = cols * rows
    cell_w, cell_h = 350, 390
    pad = 12
    font_b = load_font(16)
    font_s = load_font(13)
    src_badge = {"camera": ("CAM", (35, 77, 55)), "phone": ("DAD", (47, 108, 168)), "mom": ("MOM", (150, 74, 52))}

    sheet_paths = []
    for s_idx in range(0, len(photos), per_sheet):
        chunk = photos[s_idx:s_idx + per_sheet]
        sheet_num = s_idx // per_sheet + 1
        actual_rows = math.ceil(len(chunk) / cols)
        W = cols * (cell_w + pad) + pad
        H = 54 + actual_rows * (cell_h + pad) + pad
        canvas = Image.new("RGB", (W, H), (245, 241, 232))
        draw = ImageDraw.Draw(canvas)

        t0 = (chunk[0]["time_tw"] or "")[11:19]
        t1 = (chunk[-1]["time_tw"] or "")[11:19]
        header = f"Sheet {sheet_num:02d}  |  {chunk[0]['pid']}..{chunk[-1]['pid']}  |  {t0} ~ {t1}  ({len(chunk)} photos)"
        draw.text((pad, 14), header, fill=(24, 54, 38), font=load_font(22))

        for i, ph in enumerate(chunk):
            r = i // cols
            c = i % cols
            x0 = pad + c * (cell_w + pad)
            y0 = 54 + pad + r * (cell_h + pad)

            # Card background (highlight burst dupes or blur)
            bg = (255, 253, 248)
            border = (205, 196, 178)
            if ph.get("blur_flag"):
                border = (200, 60, 50)
            elif ph.get("burst_is_best"):
                border = (35, 120, 70)
            elif ph.get("burst_group") is not None:
                bg = (242, 238, 228)
            draw.rectangle([x0, y0, x0 + cell_w, y0 + cell_h], fill=bg, outline=border, width=2)

            # Paste thumbnail centered in top 320px box
            im = Image.open(ph["thumb"])
            im.thumbnail((cell_w - 16, 310), Image.Resampling.LANCZOS)
            ix = x0 + (cell_w - im.width) // 2
            iy = y0 + 8 + (310 - im.height) // 2
            canvas.paste(im, (ix, iy))

            # Draw source badge top-left
            lbl, col = src_badge.get(ph["source_key"], ("?", (80, 80, 80)))
            draw.rectangle([x0 + 8, y0 + 8, x0 + 60, y0 + 30], fill=col)
            draw.text((x0 + 14, y0 + 10), lbl, fill=(255, 255, 255), font=font_s)

            # Burst / Face / Blur tags top-right
            flags = []
            if ph["face_count"] > 0:
                flags.append(f"F:{ph['face_count']}")
            if ph.get("burst_group") is not None:
                flags.append(f"B{ph['burst_group']}{'*' if ph.get('burst_is_best') else ''}")
            if ph.get("blur_flag"):
                flags.append("BLUR")
            if flags:
                ftxt = " ".join(flags)
                draw.rectangle([x0 + cell_w - 115, y0 + 8, x0 + cell_w - 8, y0 + 30], fill=(30, 35, 30))
                draw.text((x0 + cell_w - 110, y0 + 10), ftxt, fill=(250, 244, 215), font=font_s)

            # Caption lines
            tstr = (ph["time_tw"] or "")[11:19]
            line1 = f"{ph['pid']}  {tstr}  {'V' if ph['orient']=='portrait' else 'H'}"
            line2 = f"{ph['name'][:26]} | S:{int(ph['sharp_global'])}"
            draw.text((x0 + 10, y0 + 326), line1, fill=(28, 32, 26), font=font_b)
            draw.text((x0 + 10, y0 + 354), line2, fill=(90, 85, 74), font=font_s)

        out_p = os.path.join(PHOTO_SHEET_DIR, f"sheet_{sheet_num:02d}.jpg")
        canvas.save(out_p, "JPEG", quality=86)
        sheet_paths.append(out_p)
    return sheet_paths


def build_video_contact_sheets(videos):
    os.makedirs(VIDEO_SHEET_DIR, exist_ok=True)
    per_sheet = 6
    row_h = 280
    W = 1600
    pad = 14
    font_h = load_font(20)
    font_m = load_font(15)
    src_badge = {"phone": ("DAD", (47, 108, 168)), "mom": ("MOM", (150, 74, 52))}

    sheet_paths = []
    for s_idx in range(0, len(videos), per_sheet):
        chunk = videos[s_idx:s_idx + per_sheet]
        sheet_num = s_idx // per_sheet + 1
        H = 54 + len(chunk) * (row_h + pad) + pad
        canvas = Image.new("RGB", (W, H), (245, 241, 232))
        draw = ImageDraw.Draw(canvas)
        header = f"Video Sheet {sheet_num:02d}  |  {chunk[0]['vid']}..{chunk[-1]['vid']}  ({len(chunk)} clips)"
        draw.text((pad, 14), header, fill=(24, 54, 38), font=load_font(22))

        for i, v in enumerate(chunk):
            y0 = 54 + pad + i * (row_h + pad)
            draw.rectangle([pad, y0, W - pad, y0 + row_h], fill=(255, 253, 248), outline=(198, 188, 170), width=2)

            # Left info column (340px)
            lbl, col = src_badge.get(v["source_key"], ("?", (80, 80, 80)))
            draw.rectangle([pad + 12, y0 + 12, pad + 72, y0 + 38], fill=col)
            draw.text((pad + 20, y0 + 15), lbl, fill=(255, 255, 255), font=font_m)
            draw.text((pad + 84, y0 + 12), f"{v['vid']}  {(v['time_tw'] or '')[11:19]}", fill=(24, 54, 38), font=font_h)

            info_lines = [
                f"File: {v['name'][:30]}",
                f"Dur : {v['duration']}s | {v['width']}x{v['height']} ({'V' if v['orient']=='portrait' else 'H'})",
                f"Size: {v['size_mb']} MB | UUID6s: {'YES' if v['is_uuid6s'] else 'no'}",
                f"Audio: {v['mean_vol_db']} dB (max {v['max_vol_db']} dB)" if v["has_audio"] else "Audio: NONE",
                f"Scenes: {v['scene_count']} | Best poster: {v['best_poster_t']}s",
                f"GPS: {'YES' if v['gps_lat'] is not None else 'no'} | Color: {v['color_primaries']}/{v['color_transfer']}",
            ]
            for li, txt in enumerate(info_lines):
                draw.text((pad + 14, y0 + 52 + li * 30), txt, fill=(55, 52, 46), font=font_m)

            # 4 storyboard frames on right
            fx_start = pad + 355
            slot_w = (W - pad - fx_start - 16) // 4
            for fi, fr in enumerate(v["frames"][:4]):
                fx = fx_start + fi * slot_w
                im = Image.open(fr["path"])
                im.thumbnail((slot_w - 12, row_h - 42), Image.Resampling.LANCZOS)
                ix = fx + (slot_w - im.width) // 2
                iy = y0 + 10 + (row_h - 42 - im.height) // 2
                canvas.paste(im, (ix, iy))
                draw.text((fx + 10, y0 + row_h - 28), f"@{fr['t']}s (S:{int(fr['sharp'])})", fill=(80, 76, 68), font=load_font(13))

        out_p = os.path.join(VIDEO_SHEET_DIR, f"video_sheet_{sheet_num:02d}.jpg")
        canvas.save(out_p, "JPEG", quality=86)
        sheet_paths.append(out_p)
    return sheet_paths


def main():
    t0 = time.time()
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(EXIF_JSON, "r", encoding="utf-8") as f:
        recs = json.load(f)

    img_recs = [r for r in recs if r["kind"] == "image"]
    vid_recs = [r for r in recs if r["kind"] == "video"]
    print(f"Analyzing {len(img_recs)} photos and {len(vid_recs)} videos...")

    # Parallel photo analysis
    photos = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(analyze_single_photo, [(i + 1, r) for i, r in enumerate(img_recs)]):
            photos.append(res)
            if len(photos) % 50 == 0:
                print(f"  Photos done: {len(photos)}/{len(img_recs)} ({time.time()-t0:.1f}s)", flush=True)

    # Burst / near-duplicate clustering (same source or within 90s, phash dist <= 9)
    from datetime import datetime
    parsed_t = [datetime.fromisoformat(p["time_tw"]) if p["time_tw"] else None for p in photos]
    ph_objs = [imagehash.hex_to_hash(p["phash"]) for p in photos]
    burst_id = 0
    assigned = [None] * len(photos)
    for i in range(len(photos)):
        if assigned[i] is not None:
            continue
        group = [i]
        for j in range(i + 1, len(photos)):
            if assigned[j] is not None:
                continue
            if parsed_t[i] and parsed_t[j]:
                dt = abs((parsed_t[j] - parsed_t[i]).total_seconds())
                if dt > 120:
                    break
            dist = ph_objs[i] - ph_objs[j]
            if dist <= 10:
                group.append(j)
        if len(group) > 1:
            burst_id += 1
            # Pick sharpest (preferring face sharpness if available)
            best_idx = max(group, key=lambda idx: (photos[idx]["face_count"] > 0, photos[idx]["best_face_sharp"] or photos[idx]["sharp_global"]))
            for idx in group:
                assigned[idx] = burst_id
                photos[idx]["burst_group"] = burst_id
                photos[idx]["burst_size"] = len(group)
                photos[idx]["burst_is_best"] = (idx == best_idx)

    # Flag low-sharpness outliers (adaptive threshold: sharp < 45 and no sharp face)
    for p in photos:
        face_sh = p["best_face_sharp"]
        p["blur_flag"] = (p["sharp_global"] < 40.0) and (face_sh is None or face_sh < 50.0)
        p["overexp_flag"] = p["pct_over"] > 12.0
        p["underexp_flag"] = p["pct_under"] > 20.0

    # Parallel video analysis
    videos = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(analyze_single_video, [(i + 1, r) for i, r in enumerate(vid_recs)]):
            videos.append(res)
            if len(videos) % 6 == 0:
                print(f"  Videos done: {len(videos)}/{len(vid_recs)} ({time.time()-t0:.1f}s)", flush=True)

    photo_sheets = build_photo_contact_sheets(photos)
    video_sheets = build_video_contact_sheets(videos)

    summary = {
        "total_photos": len(photos),
        "total_videos": len(videos),
        "burst_groups": burst_id,
        "photos_in_bursts": sum(1 for p in photos if p.get("burst_group") is not None),
        "blur_flagged": [p["pid"] for p in photos if p["blur_flag"]],
        "overexp_flagged": [p["pid"] for p in photos if p["overexp_flag"]],
        "underexp_flagged": [p["pid"] for p in photos if p["underexp_flag"]],
        "photos_with_faces": sum(1 for p in photos if p["face_count"] > 0),
        "photo_sheets": photo_sheets,
        "video_sheets": video_sheets,
    }
    with open(os.path.join(OUT_DIR, "gate2_analysis.json"), "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "photos": photos, "videos": videos}, f, ensure_ascii=False, indent=2)

    print("\n=== GATE 2 ANALYSIS COMPLETE ===", f"({time.time()-t0:.1f}s)")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

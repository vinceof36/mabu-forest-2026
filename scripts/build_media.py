#!/usr/bin/env python3
"""High-quality media builder for Mabu Forest 2026 website.
- 81 curated photos -> sRGB ICC, baked orientation, EXIF/GPS stripped, WebP q=88 method=6 (max 1800px)
- 22 curated videos -> H.264 (slow, CRF 20, yuv420p, BT.709) + AAC 192k loudnorm (or -an for loops) + faststart + map_metadata -1
- Crisp WebP posters for all 22 videos + user-verified V17.vtt + LINE/OG 1200x630 cover
"""

import concurrent.futures
import io
import json
import os
import subprocess
import time
from PIL import Image, ImageCms, ImageOps

REPO = "/home/antigravity/vinceof36/mabu-forest-2026"
PHOTO_OUT = os.path.join(REPO, "assets", "photos")
VIDEO_OUT = os.path.join(REPO, "assets", "videos")
os.makedirs(PHOTO_OUT, exist_ok=True)
os.makedirs(VIDEO_OUT, exist_ok=True)

with open("/home/antigravity/mabu-raw/gate2/gate2_analysis.json", "r", encoding="utf-8") as f:
    RAW = json.load(f)
PMAP = {p["pid"]: p for p in RAW["photos"]}
VMAP = {v["vid"]: v for v in RAW["videos"]}

SRGB_PROFILE = ImageCms.createProfile("sRGB")
SRGB_BYTES = ImageCms.ImageCmsProfile(SRGB_PROFILE).tobytes()

CHAPTER_PHOTOS = [
    ("ch1", "11:18–12:23", "入山尋光・林蔭晨光與草地野餐",
     ["P001","P002","P011","P016","P017","P025","P033","P035","P040","P048","P054","P066",
      "P069","P070","P079","P093","P104","P105","P106","P108","P109","P111","P114","P116"]),
    ("ch2", "12:48–13:59", "樹下野餐午餐與兩人偷閒時刻",
     ["P117","P118","P120","P121","P123","P124","P127","P130","P131","P133","P137","P140"]),
    ("ch3", "14:04–15:01", "愛心沙坑大工程 × 媽媽草地放空",
     ["P143","P150","P156","P157","P162","P168","P171","P173","P180","P191","P195","P198"]),
    ("ch4", "15:07–15:41", "冰淇淋、全家福與小小搬運工",
     ["P208","P209","P212","P217","P220","P225","P227","P229","P232","P234","P238","P248","P255","P263"]),
    ("ch5", "15:45–16:37", "黃金時刻・荷花池找青蛙與撿松果",
     ["P268","P269","P274","P278","P279","P282","P293","P300","P303","P304","P308"]),
    ("ch6", "16:43–17:14", "市集點燈・橘子美食與樹梢明月",
     ["P309","P310","P318","P319","P320","P326","P328","P329"]),
]

# (vid, chapter, mode, start_s, end_s, poster_offset_s, has_vtt)
# mode: 'audio' (clickable player with sound) | 'loop' (silent autoplay loop polaroid)
VIDEO_SPECS = [
    # Ch.1
    ("V01", "ch1", "loop",  0.0,  6.5,  1.2, False),
    ("V05", "ch1", "loop", 10.0, 17.0,  2.5, False),
    ("V06", "ch1", "loop",  0.0,  6.0,  2.0, False),
    # Ch.2
    ("V09", "ch2", "loop",  0.0,  6.0,  2.0, False),
    # Ch.3
    ("V10", "ch3", "audio", 45.0, 56.78, 5.5, False),
    ("V12", "ch3", "audio",  0.0, 22.16, 4.0, False),
    ("V13", "ch3", "loop",   2.0,  8.0,  2.0, False),
    # Ch.4
    ("V14", "ch4", "audio",  0.0, 10.10, 1.0, False),
    ("V15", "ch4", "loop",   0.0,  6.0,  2.0, False),
    ("V16", "ch4", "loop",   0.0,  7.5,  2.5, False),
    # Ch.5
    ("V17", "ch5", "audio",  0.0, 14.63, 2.0, True),
    ("V21", "ch5", "audio", 30.0, 42.0,  4.0, False),
    ("V26", "ch5", "audio",  2.0, 12.0,  3.5, False),
    ("V27", "ch5", "loop",   0.0,  7.75, 2.5, False),
    ("V28", "ch5", "loop",   1.0,  7.0,  2.5, False),
    ("V30", "ch5", "audio", 38.0, 48.77, 3.5, False),
    ("V31", "ch5", "audio",  4.0, 13.42, 8.0, False),
    # Ch.6
    ("V32", "ch6", "loop",   0.0,  6.0,  2.0, False),
    ("V33", "ch6", "loop",   0.0,  6.0,  2.0, False),
    ("V34", "ch6", "loop",   0.0,  6.0,  2.0, False),
    ("V35", "ch6", "loop",   0.0,  6.0,  2.0, False),
    ("V36", "ch6", "loop",   0.0,  6.0,  2.0, False),
]


def convert_photo(pid: str):
    p = PMAP[pid]
    img = Image.open(p["path"])
    img = ImageOps.exif_transpose(img)
    if "icc_profile" in img.info and img.info["icc_profile"]:
        try:
            src_prof = ImageCms.ImageCmsProfile(io.BytesIO(img.info["icc_profile"]))
            img = ImageCms.profileToProfile(img, src_prof, SRGB_PROFILE, outputMode="RGB")
        except Exception:
            img = img.convert("RGB")
    else:
        img = img.convert("RGB")

    # Max 1800px long edge for crisp Retina desktop/mobile & lightbox
    img.thumbnail((1800, 1800), Image.Resampling.LANCZOS)
    w, h = img.size
    out_path = os.path.join(PHOTO_OUT, f"{pid}.webp")
    # Save WITHOUT exif (completely strips GPS, camera serial, orientation tags), WITH clean sRGB ICC
    img.save(out_path, format="WEBP", quality=88, method=6, icc_profile=SRGB_BYTES)

    # Safe face-aware object-position
    faces = sorted(p["faces"], key=lambda f: f["w"] * f["h"], reverse=True)
    if faces:
        # Compute weighted center of major faces, biased slightly upward to protect top of head
        top_min = min(f["y"] for f in faces[:3])
        cx = sum((f["x"] + f["w"] * 0.5) * (f["w"] * f["h"]) for f in faces[:3]) / max(sum(f["w"] * f["h"] for f in faces[:3]), 1e-6)
        cy = sum((f["y"] + f["h"] * 0.42) * (f["w"] * f["h"]) for f in faces[:3]) / max(sum(f["w"] * f["h"] for f in faces[:3]), 1e-6)
        # Protect top of head for tall portrait crops
        cy = min(cy, top_min + 0.28)
        obj_x = max(15, min(85, int(round(cx * 100))))
        obj_y = max(12, min(85, int(round(cy * 100))))
    else:
        obj_x, obj_y = 50, 50

    return {
        "pid": pid,
        "source": p["source_key"],
        "time": (p["time_tw"] or "")[11:16],
        "time_full": p["time_tw"],
        "file": f"assets/photos/{pid}.webp",
        "width": w,
        "height": h,
        "orient": "portrait" if h > w else "landscape",
        "obj_pos": f"{obj_x}% {obj_y}%",
        "size_kb": round(os.path.getsize(out_path) / 1024, 1),
    }


def convert_video(spec):
    vid, ch, mode, s0, s1, poster_off, has_vtt = spec
    v = VMAP[vid]
    src = v["path"]
    out_mp4 = os.path.join(VIDEO_OUT, f"{vid}.mp4")
    out_poster = os.path.join(VIDEO_OUT, f"{vid}_poster.webp")
    dur = max(0.5, s1 - s0)

    # Scale cleanly to max 720p short side (divisible by 2)
    if v["orient"] == "landscape":
        vf = "scale='min(1280,iw)':-2:flags=lanczos,format=yuv420p"
    else:
        vf = "scale='min(720,iw)':-2:flags=lanczos,format=yuv420p"

    # Slightly smaller bitrate cap for silent loops so page stays snappy
    crf = "20" if mode == "audio" else "22"

    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if s0 > 0:
        cmd += ["-ss", f"{s0:.2f}"]
    cmd += ["-i", src, "-t", f"{dur:.2f}"]
    cmd += [
        "-vf", vf,
        "-c:v", "libx264", "-preset", "slow", "-crf", crf,
        "-profile:v", "high", "-level", "4.1",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    ]
    if mode == "audio":
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ac", "2", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11"]
    else:
        cmd += ["-an"]

    # Strict privacy & streaming: strip ALL metadata (GPS/device) + move moov atom to front
    cmd += ["-map_metadata", "-1", "-movflags", "+faststart", out_mp4]
    subprocess.run(cmd, check=True)

    # Extract crisp poster from the ALREADY transcoded BT.709 oriented MP4 (zero rotation/GPS issues!)
    tmp_png = os.path.join(VIDEO_OUT, f"{vid}_poster_tmp.png")
    pt = min(max(0.2, poster_off), max(0.2, dur - 0.3))
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-ss", f"{pt:.2f}", "-i", out_mp4,
        "-frames:v", "1", tmp_png
    ], check=True)
    pim = Image.open(tmp_png).convert("RGB")
    pw, ph = pim.size
    pim.save(out_poster, format="WEBP", quality=86, method=6, icc_profile=SRGB_BYTES)
    os.remove(tmp_png)

    return {
        "vid": vid,
        "chapter": ch,
        "mode": mode,
        "source": v["source_key"],
        "time": (v["time_tw"] or "")[11:16],
        "duration": round(dur, 1),
        "orient": v["orient"],
        "width": pw,
        "height": ph,
        "file": f"assets/videos/{vid}.mp4",
        "poster": f"assets/videos/{vid}_poster.webp",
        "vtt": f"assets/videos/{vid}.vtt" if has_vtt else None,
        "size_mb": round(os.path.getsize(out_mp4) / 1e6, 2),
    }


def write_v17_vtt():
    vtt = """WEBVTT

00:00.300 --> 00:02.300
不要嚇牠

00:02.300 --> 00:04.800
你嚇牠就跑走了 就沒有了

00:04.800 --> 00:07.500
牠剛才在水裡面跳耶

00:07.500 --> 00:09.600
哪裡

00:09.600 --> 00:11.600
這裡啦

00:11.600 --> 00:13.600
這個我剛剛看過

00:13.600 --> 00:14.600
這個應該是剛剛的第一隻
"""
    with open(os.path.join(VIDEO_OUT, "V17.vtt"), "w", encoding="utf-8") as f:
        f.write(vtt)


def build_og_cover():
    """Create crisp 1200x630 LINE / Open Graph cover from P070 (iconic sunlit Mabu Forest market avenue)."""
    p = PMAP["P070"]
    img = Image.open(p["path"])
    img = ImageOps.exif_transpose(img)
    if "icc_profile" in img.info and img.info["icc_profile"]:
        try:
            img = ImageCms.profileToProfile(img, ImageCms.ImageCmsProfile(io.BytesIO(img.info["icc_profile"])), SRGB_PROFILE, outputMode="RGB")
        except Exception:
            img = img.convert("RGB")
    else:
        img = img.convert("RGB")
    # Center-lower crop to 1200x630 so tall trees & market tents both frame nicely
    target_w, target_h = 1200, 630
    scale = max(target_w / img.width, target_h / img.height)
    img = img.resize((int(round(img.width * scale)), int(round(img.height * scale))), Image.Resampling.LANCZOS)
    x0 = (img.width - target_w) // 2
    y0 = int((img.height - target_h) * 0.62)
    og = img.crop((x0, y0, x0 + target_w, y0 + target_h))
    out_og = os.path.join(REPO, "assets", "og-cover.jpg")
    og.save(out_og, format="JPEG", quality=88, optimize=True, icc_profile=SRGB_BYTES)
    print(f"Saved OG cover: {out_og} ({os.path.getsize(out_og)/1024:.1f} KB)")


def main():
    t0 = time.time()
    all_pids = [pid for _, _, _, pids in CHAPTER_PHOTOS for pid in pids]
    print(f"Converting {len(all_pids)} photos and {len(VIDEO_SPECS)} videos...", flush=True)

    photo_results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(convert_photo, all_pids):
            photo_results[res["pid"]] = res
            if len(photo_results) % 20 == 0 or len(photo_results) == len(all_pids):
                print(f"  Photos: {len(photo_results)}/{len(all_pids)} ({time.time()-t0:.1f}s)", flush=True)

    build_og_cover()
    write_v17_vtt()

    video_results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        for res in ex.map(convert_video, VIDEO_SPECS):
            video_results[res["vid"]] = res
            print(f"  Video {res['vid']} ({res['mode']}, {res['duration']}s): {res['size_mb']} MB ({time.time()-t0:.1f}s)", flush=True)

    manifest = {
        "chapters": [
            {"id": cid, "range": rng, "title": title, "photos": [photo_results[pid] for pid in pids]}
            for cid, rng, title, pids in CHAPTER_PHOTOS
        ],
        "videos": [video_results[spec[0]] for spec in VIDEO_SPECS],
    }
    mpath = os.path.join(REPO, "assets", "media_manifest.json")
    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    tot_p_mb = sum(r["size_kb"] for r in photo_results.values()) / 1024
    tot_v_mb = sum(r["size_mb"] for r in video_results.values())
    max_v_mb = max(r["size_mb"] for r in video_results.values())
    print(f"\nDONE in {time.time()-t0:.1f}s!")
    print(f"  81 Photos total : {tot_p_mb:.2f} MB")
    print(f"  22 Videos total : {tot_v_mb:.2f} MB (largest single video: {max_v_mb:.2f} MB)")
    print(f"  Grand total     : {tot_p_mb + tot_v_mb:.2f} MB")


if __name__ == "__main__":
    main()

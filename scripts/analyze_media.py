#!/usr/bin/env python3
"""Extract EXIF, QuickTime timestamps, GPS, HDR, Live Photo IDs, and gear info via exiftool."""

import json
import os
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

RAW_BASE = "/home/antigravity/mabu-raw"
OUT_JSON = os.path.join(RAW_BASE, "exif_full.json")
TZ_TW = timezone(timedelta(hours=8))

SOURCES = ["camera", "phone", "mom"]
TAG_ARGS = [
    "-FileName", "-Directory", "-FileSize", "-MIMEType", "-FileType",
    "-Make", "-Model", "-LensModel", "-FocalLength", "-FocalLengthIn35mmFormat",
    "-FNumber", "-ExposureTime", "-ISO", "-WhiteBalance", "-ColorSpace",
    "-ICCProfileName", "-ProfileDescription",
    "-ImageWidth", "-ImageHeight", "-Orientation", "-Rotation",
    "-Duration", "-VideoFrameRate", "-CompressorID", "-CompressorName",
    "-ColorPrimaries", "-TransferCharacteristics", "-MatrixCoefficients",
    "-HDRFormat", "-DolbyVision",
    "-DateTimeOriginal", "-CreateDate", "-MediaCreateDate", "-TrackCreateDate",
    "-CreationDate", "-OffsetTimeOriginal", "-OffsetTime", "-SubSecDateTimeOriginal",
    "-GPSLatitude", "-GPSLongitude", "-GPSAltitude", "-GPSCoordinates",
    "-LocationISO6709", "-GPSDateTime",
    "-ContentIdentifier", "-MediaGroupUUID", "-LivePhotoAuto", "-StillImageTime",
    "-AudioChannels", "-AudioSampleRate", "-Title", "-Comment",
]


def parse_dt(s: str, default_tz=None):
    if not s or not isinstance(s, str):
        return None
    s = s.strip()
    if s.startswith("0000:00:00"):
        return None
    # Remove fractional seconds if present for simpler parsing
    s_clean = re.sub(r"\.\d+", "", s)
    # Try ISO with offset (+08:00 / Z)
    for fmt in (
        "%Y:%m:%d %H:%M:%S%z",
        "%Y-%m-%d %H:%M:%S%z",
        "%Y:%m:%d %H:%M:%SZ",
        "%Y:%m:%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S%z",
    ):
        try:
            dt = datetime.strptime(s_clean, fmt)
            if dt.tzinfo is None and default_tz is not None:
                dt = dt.replace(tzinfo=default_tz)
            return dt
        except ValueError:
            pass
    return None


def parse_iso6709(s: str):
    if not s or not isinstance(s, str):
        return None
    m = re.match(r"([+-]\d+(?:\.\d+)?)([+-]\d+(?:\.\d+)?)([+-]\d+(?:\.\d+)?)?", s.strip())
    if not m:
        return None
    return float(m.group(1)), float(m.group(2)), (float(m.group(3)) if m.group(3) else None)


def main():
    paths = [os.path.join(RAW_BASE, k) for k in SOURCES if os.path.isdir(os.path.join(RAW_BASE, k))]
    cmd = ["exiftool", "-j", "-n", "-G1", "-s", *TAG_ARGS, *paths]
    print("Running exiftool on", paths)
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    raw = json.loads(res.stdout)
    print(f"Extracted metadata for {len(raw)} files")

    records = []
    content_id_map = defaultdict(list)

    for item in raw:
        src_file = item.get("SourceFile", "")
        rel = os.path.relpath(src_file, RAW_BASE)
        source_key = rel.split(os.sep, 1)[0]
        fname = os.path.basename(src_file)

        def pick(*suffixes):
            for suf in suffixes:
                for k, v in item.items():
                    if k.endswith(":" + suf) or k == suf:
                        if v not in (None, ""):
                            return v
            return None

        mime = pick("MIMEType") or ""
        is_video = mime.startswith("video/")
        is_image = mime.startswith("image/")

        # Time extraction (prefer exact offset-aware fields)
        subsec_orig = pick("SubSecDateTimeOriginal")
        creation_date = pick("CreationDate")
        dt_orig = pick("DateTimeOriginal")
        offset_orig = pick("OffsetTimeOriginal") or pick("OffsetTime")
        create_date = pick("CreateDate")
        media_create = pick("MediaCreateDate")

        chosen_raw = None
        chosen_field = None
        chosen_dt = None

        if subsec_orig:
            chosen_dt = parse_dt(str(subsec_orig), default_tz=TZ_TW)
            chosen_raw, chosen_field = str(subsec_orig), "SubSecDateTimeOriginal"
        elif creation_date:
            chosen_dt = parse_dt(str(creation_date), default_tz=TZ_TW)
            chosen_raw, chosen_field = str(creation_date), "CreationDate"
        elif dt_orig:
            raw_str = str(dt_orig)
            if offset_orig and "+" not in raw_str and "Z" not in raw_str:
                raw_str = raw_str + str(offset_orig)
            chosen_dt = parse_dt(raw_str, default_tz=TZ_TW)
            chosen_raw, chosen_field = raw_str, "DateTimeOriginal"
        elif media_create:
            # QuickTime MediaCreateDate is normally UTC!
            chosen_dt = parse_dt(str(media_create), default_tz=timezone.utc)
            chosen_raw, chosen_field = str(media_create), "MediaCreateDate(UTC?)"
        elif create_date:
            chosen_dt = parse_dt(str(create_date), default_tz=TZ_TW)
            chosen_raw, chosen_field = str(create_date), "CreateDate"

        # Filename timestamp fallback check (for Android phone 20261122_HHMMSS)
        fn_dt = None
        m_fn = re.match(r"(\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})(\d{2})", fname)
        if m_fn:
            try:
                fn_dt = datetime(*map(int, m_fn.groups()), tzinfo=TZ_TW)
            except ValueError:
                pass

        # GPS extraction
        lat = pick("GPSLatitude")
        lon = pick("GPSLongitude")
        alt = pick("GPSAltitude")
        iso6709 = pick("LocationISO6709")
        if (lat is None or lon is None) and iso6709:
            parsed = parse_iso6709(str(iso6709))
            if parsed:
                lat, lon, alt = parsed[0], parsed[1], parsed[2] if alt is None else alt
        if (lat is None or lon is None):
            gc = pick("GPSCoordinates")
            if isinstance(gc, str):
                nums = re.findall(r"[+-]?\d+(?:\.\d+)?", gc)
                if len(nums) >= 2:
                    lat, lon = float(nums[0]), float(nums[1])

        cid = pick("ContentIdentifier", "MediaGroupUUID")
        if cid:
            content_id_map[str(cid)].append((source_key, fname, mime))

        rec = {
            "source_key": source_key,
            "name": fname,
            "path": src_file,
            "size": int(pick("FileSize") or os.path.getsize(src_file)),
            "mime": mime,
            "kind": "video" if is_video else ("image" if is_image else "other"),
            "make": pick("Make"),
            "model": pick("Model"),
            "lens": pick("LensModel"),
            "focal_mm": pick("FocalLength"),
            "focal_35mm": pick("FocalLengthIn35mmFormat"),
            "fnum": pick("FNumber"),
            "shutter": pick("ExposureTime"),
            "iso": pick("ISO"),
            "icc": pick("ICCProfileName", "ProfileDescription"),
            "color_space": pick("ColorSpace"),
            "width": pick("ImageWidth"),
            "height": pick("ImageHeight"),
            "orientation": pick("Orientation"),
            "rotation": pick("Rotation"),
            "duration": pick("Duration"),
            "fps": pick("VideoFrameRate"),
            "codec": pick("CompressorID", "CompressorName"),
            "color_primaries": pick("ColorPrimaries"),
            "transfer": pick("TransferCharacteristics"),
            "matrix": pick("MatrixCoefficients"),
            "hdr_format": pick("HDRFormat"),
            "dolby_vision": pick("DolbyVision"),
            "time_field": chosen_field,
            "time_raw": chosen_raw,
            "time_tw": chosen_dt.astimezone(TZ_TW).isoformat() if chosen_dt else None,
            "filename_time_tw": fn_dt.isoformat() if fn_dt else None,
            "offset_orig": offset_orig,
        }

        def safe_float(v):
            try:
                return float(v)
            except (TypeError, ValueError):
                return None

        rec["gps_lat"] = safe_float(lat)
        rec["gps_lon"] = safe_float(lon)
        rec["gps_alt"] = safe_float(alt)
        rec["content_id"] = str(cid) if cid else None
        rec["still_image_time"] = pick("StillImageTime")
        rec["audio_channels"] = pick("AudioChannels")
        rec["audio_rate"] = pick("AudioSampleRate")
        records.append(rec)

    # Sort chronologically by Taiwan time
    records.sort(key=lambda r: (r["time_tw"] or r["filename_time_tw"] or "9999", r["source_key"], r["name"]))

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    print("\n=== SUMMARY BY SOURCE ===")
    for k in SOURCES:
        sub = [r for r in records if r["source_key"] == k]
        imgs = [r for r in sub if r["kind"] == "image"]
        vids = [r for r in sub if r["kind"] == "video"]
        with_gps = [r for r in sub if r["gps_lat"] is not None]
        times = [r["time_tw"] for r in sub if r["time_tw"]]
        models = Counter(r["model"] for r in sub if r["model"])
        iccs = Counter(r["icc"] for r in imgs if r["icc"])
        hdrs = [r["name"] for r in vids if r["transfer"] or r["hdr_format"] or r["dolby_vision"] or (r["color_primaries"] and "2020" in str(r["color_primaries"]))]
        print(f"\n[{k}] total={len(sub)} (img={len(imgs)}, vid={len(vids)}), with_gps={len(with_gps)}")
        print(f"  models: {dict(models)}")
        if times:
            print(f"  time range (TW): {min(times)}  -->  {max(times)}")
        if iccs:
            print(f"  image ICC profiles: {dict(iccs)}")
        if hdrs:
            print(f"  video color tags count: {len(hdrs)} (sample: {hdrs[:5]})")

    print("\n=== LIVE PHOTO / SHARED CONTENT IDENTIFIERS ===")
    pairs = {cid: lst for cid, lst in content_id_map.items() if len(lst) > 1}
    print(f"  Shared ContentIdentifier groups: {len(pairs)}")
    for cid, lst in list(pairs.items())[:15]:
        print(f"    {cid}: {lst}")
    uuid_movs = [r["name"] for r in records if r["source_key"] == "mom" and re.match(r"^[0-9A-F]{8}-", r["name"])]
    print(f"  Mom UUID .mov files ({len(uuid_movs)}): {uuid_movs}")
    for nm in uuid_movs:
        rec = next(r for r in records if r["name"] == nm)
        print(f"    {nm}: dur={rec['duration']}, time={rec['time_tw']}, gps=({rec['gps_lat']},{rec['gps_lon']}), cid={rec['content_id']}, still_t={rec['still_image_time']}")

    print("\n=== VIDEO COLOR / ROTATION / CODEC CHECK ===")
    for r in records:
        if r["kind"] == "video":
            print(f"  {r['source_key']:5s} {r['name']:40s} dur={str(r['duration']):6s}s {r['width']}x{r['height']} rot={r['rotation']} fps={r['fps']} prim={r['color_primaries']} xfer={r['transfer']} dv={r['dolby_vision']} gps={'Y' if r['gps_lat'] is not None else 'N'} time={r['time_tw']}")

    print("\n=== TIMEZONE / FILENAME DISCREPANCY CHECK (phone) ===")
    for r in records:
        if r["source_key"] == "phone" and r["filename_time_tw"] and r["time_tw"]:
            dt_ex = datetime.fromisoformat(r["time_tw"])
            dt_fn = datetime.fromisoformat(r["filename_time_tw"])
            diff = abs((dt_ex - dt_fn).total_seconds())
            if diff > 120:
                print(f"  DIFF {diff:.0f}s: {r['name']} exif={r['time_tw']} ({r['time_field']}) vs filename={r['filename_time_tw']}")

    print("\n=== GPS BOUNDING BOX / CLUSTERS (ANALYSIS ONLY - DO NOT PUBLISH RAW) ===")
    gps_pts = [r for r in records if r["gps_lat"] is not None]
    print(f"  Total files with GPS: {len(gps_pts)} / {len(records)}")
    if gps_pts:
        lats = [r["gps_lat"] for r in gps_pts]
        lons = [r["gps_lon"] for r in gps_pts]
        print(f"  Overall lat range: {min(lats):.5f} .. {max(lats):.5f}")
        print(f"  Overall lon range: {min(lons):.5f} .. {max(lons):.5f}")
        # Coarse grid ~50m clusters for overview
        clusters = defaultdict(list)
        for r in gps_pts:
            key = (round(r["gps_lat"], 3), round(r["gps_lon"], 3))
            clusters[key].append(r)
        print("  ~110m grid clusters:")
        for (cla, clo), items in sorted(clusters.items(), key=lambda kv: min(x["time_tw"] or "" for x in kv[1])):
            ts = [x["time_tw"][11:16] for x in items if x["time_tw"]]
            srcs = Counter(x["source_key"] for x in items)
            print(f"    ({cla:.3f}, {clo:.3f}): n={len(items):3d}, time={min(ts) if ts else '?'}..{max(ts) if ts else '?'}, sources={dict(srcs)}")


if __name__ == "__main__":
    main()

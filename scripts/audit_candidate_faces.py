#!/usr/bin/env python3
"""Build high-res face-crop & framing audit sheets for all 97 candidate photos."""

import io
import json
import math
import os
from PIL import Image, ImageCms, ImageDraw, ImageFont, ImageOps

with open("/home/antigravity/mabu-raw/gate2/gate2_analysis.json", "r", encoding="utf-8") as f:
    data = json.load(f)
pmap = {p["pid"]: p for p in data["photos"]}

CANDIDATES = [
    # Ch.1 (31)
    'P001','P002','P005','P011','P016','P017','P018','P025','P033','P035','P038','P040','P043','P048','P054',
    'P066','P067','P069','P070','P079','P080','P087','P093','P104','P105','P106','P108','P109','P111','P114','P116',
    # Ch.2 (13)
    'P117','P118','P120','P121','P123','P124','P127','P130','P131','P133','P137','P139','P140',
    # Ch.3 (15)
    'P143','P146','P150','P156','P157','P162','P168','P171','P173','P180','P182','P187','P191','P195','P198',
    # Ch.4 (19)
    'P202','P208','P209','P212','P217','P220','P225','P227','P229','P232','P234','P238','P243','P247','P248','P255','P258','P263','P266',
    # Ch.5 (11)
    'P268','P269','P274','P278','P279','P282','P293','P300','P303','P304','P308',
    # Ch.6 (8)
    'P309','P310','P318','P319','P320','P326','P328','P329',
]

OUT_DIR = "/home/antigravity/mabu-raw/gate2/face_audit"
os.makedirs(OUT_DIR, exist_ok=True)
SRGB = ImageCms.createProfile("sRGB")
FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
font_b = ImageFont.truetype(FONT_PATH, 16)
font_s = ImageFont.truetype(FONT_PATH, 13)


def open_srgb(path):
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    if "icc_profile" in img.info and img.info["icc_profile"]:
        try:
            img = ImageCms.profileToProfile(img, ImageCms.ImageCmsProfile(io.BytesIO(img.info["icc_profile"])), SRGB, outputMode="RGB")
        except Exception:
            img = img.convert("RGB")
    else:
        img = img.convert("RGB")
    return img


# Build 5 sheets (~20 photos each): each cell shows FULL thumbnail on left + HIGH-RES FACE/SUBJECT CROP on right!
per_sheet = 16  # 2 cols x 8 rows -> 7 sheets, super clear face inspection!
cols = 2
cell_w, cell_h = 840, 270
pad = 12

sheets = []
for si in range(0, len(CANDIDATES), per_sheet):
    chunk = CANDIDATES[si:si + per_sheet]
    snum = si // per_sheet + 1
    rows = math.ceil(len(chunk) / cols)
    W = cols * (cell_w + pad) + pad
    H = 48 + rows * (cell_h + pad) + pad
    canvas = Image.new("RGB", (W, H), (245, 241, 232))
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 10), f"Face & Expression Audit Sheet {snum:02d} ({chunk[0]}..{chunk[-1]})", fill=(24, 54, 38), font=ImageFont.truetype(FONT_PATH, 20))

    for i, pid in enumerate(chunk):
        p = pmap[pid]
        r, c = i // cols, i % cols
        x0 = pad + c * (cell_w + pad)
        y0 = 48 + pad + r * (cell_h + pad)
        draw.rectangle([x0, y0, x0 + cell_w, y0 + cell_h], fill=(255, 253, 248), outline=(200, 190, 170), width=2)

        img = open_srgb(p["path"])
        ow, oh = img.size

        # Left half: full frame (max 340 x 215)
        full = img.copy()
        full.thumbnail((340, 215), Image.Resampling.LANCZOS)
        canvas.paste(full, (x0 + 10 + (340 - full.width) // 2, y0 + 10 + (215 - full.height) // 2))

        # Right half: up to 2 high-res face crops (220x215 each) if faces exist, else center detail crop
        faces = sorted(p["faces"], key=lambda f: f["w"] * f["h"], reverse=True)
        rx = x0 + 362
        if faces:
            for fi, fc in enumerate(faces[:2]):
                fx, fy, fw, fh = fc["x"] * ow, fc["y"] * oh, fc["w"] * ow, fc["h"] * oh
                pad_x = fw * 0.65
                pad_y = fh * 0.65
                cx0 = max(0, int(fx - pad_x))
                cy0 = max(0, int(fy - pad_y))
                cx1 = min(ow, int(fx + fw + pad_x))
                cy1 = min(oh, int(fy + fh + pad_y))
                crop = img.crop((cx0, cy0, cx1, cy1))
                crop.thumbnail((224, 215), Image.Resampling.LANCZOS)
                px = rx + fi * 234 + (224 - crop.width) // 2
                py = y0 + 10 + (215 - crop.height) // 2
                canvas.paste(crop, (px, py))
                draw.rectangle([rx + fi * 234, y0 + 10, rx + fi * 234 + 224, y0 + 225], outline=(160, 175, 160), width=1)
        else:
            # No detected face -> center 1:1 crop to check sharpness
            s = min(ow, oh) // 2
            crop = img.crop((ow // 2 - s // 2, oh // 2 - s // 2, ow // 2 + s // 2, oh // 2 + s // 2))
            crop.thumbnail((224, 215), Image.Resampling.LANCZOS)
            canvas.paste(crop, (rx + (224 - crop.width) // 2, y0 + 10 + (215 - crop.height) // 2))
            draw.text((rx + 240, y0 + 95), "(無偵測人臉／空景)", fill=(120, 115, 105), font=font_s)

        t = (p["time_tw"] or "")[11:19]
        fsh = p["best_face_sharp"]
        info = f"{pid} | {p['source_key'].upper()} {p['name']} | {t} | faces={p['face_count']} | sharp={int(p['sharp_global'])} (face={fsh})"
        draw.text((x0 + 12, y0 + 236), info, fill=(30, 35, 28), font=font_b)

    out_p = os.path.join(OUT_DIR, f"audit_{snum:02d}.jpg")
    canvas.save(out_p, "JPEG", quality=86)
    sheets.append(out_p)
    print("Saved", out_p)

print("Done:", len(sheets), "audit sheets")

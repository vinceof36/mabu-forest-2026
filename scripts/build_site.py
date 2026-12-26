#!/usr/bin/env python3
"""Generate the handcrafted production website (index.html, styles.css, app.js) for Mabu Forest 2026.

Implements all locked decisions from Gate 1, Gate 2, Gate 2.5:
- Palette C: 月光山林雙重奏 (Fir-Mist Paper -> Ch.5 Golden Hour -> Ch.6 Moonlight Indigo) + Warm Charcoal Dark Mode
- 7 Layout Specs:
  01 Horizontal scrollable capsule nav across all devices
  02 Per-chapter highlight stream (~8-10 photos) + end-of-chapter expandable tactile photo pouch (all 81 photos)
  03 100% preserved natural photo aspect ratios (zero face/body cropping)
  04 Focus audio clips as standalone large cards (8) + 6s silent Boomerang polaroids as horizontal filmstrip reels (14)
  05 Hand-drawn clickable 6-stop footprint map right under Hero (zero raw GPS coordinates)
  06 Slight polaroid tilt (±1°) + warm charcoal-cream card stock in dark mode + concise captions
  07 3D layered tactile note cards (brass pushpins, translucent washi tape, lifted curl shadows) & Cinema Glass Subtitles for V17
- All 6 Content-Driven Interactive Effects:
  1. 6-hour sky progression (Ch.1-4 Day -> Ch.5 Golden -> Ch.6 Twilight Indigo)
  2. 《尋光護照》 6-stamp vintage forest collector
  3. 美美《Bad》抖胸 2-frame flip card (P120 <-> P121) + 3D pinned note
  4. 愛心沙坑全景 ⇄ 貫通隧道開箱 compare slider (P195 <-> P198) + 3D taped note
  5. 枯草找青蛙 interactive spotlight magnifier (P274) + V17 Cinema Glass Subtitles + 3D pinned quote note
  6. Ch.6 warm string-light bokeh particles (respects prefers-reduced-motion)
"""

import html
import json
import os
import re

REPO = "/home/antigravity/vinceof36/mabu-forest-2026"
MANIFEST_PATH = os.path.join(REPO, "assets", "media_manifest.json")
V17_VTT_PATH = os.path.join(REPO, "assets", "videos", "V17.vtt")

with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
    MANIFEST = json.load(f)

PMAP = {p["pid"]: p for ch in MANIFEST["chapters"] for p in ch["photos"]}
VMAP = {v["vid"]: v for v in MANIFEST["videos"]}

# Parse V17.vtt cues for interactive Cinema Glass Subtitles + clickable transcript strip
def parse_vtt(path: str):
    raw = open(path, "r", encoding="utf-8").read().replace("\r", "")
    cues = []
    for block in re.split(r"\n\n+", raw):
        lines = [l.strip() for l in block.strip().split("\n") if l.strip()]
        ts_idx = next((i for i, l in enumerate(lines) if "-->" in l), -1)
        if ts_idx == -1:
            continue
        a, b = [x.strip() for x in lines[ts_idx].split("-->")]
        def to_sec(s):
            parts = s.split(":")
            return int(parts[0]) * 60 + float(parts[1])
        text = " ".join(lines[ts_idx + 1:])
        if text:
            cues.append({"start": round(to_sec(a), 3), "end": round(to_sec(b), 3), "label": a[:5], "text": text})
    return cues

V17_CUES = parse_vtt(V17_VTT_PATH)

SRC_BADGE = {
    "camera": "相機",
    "phone": "爸爸手機",
    "mom": "媽媽視角",
}

# Authentic, grounded Taiwanese Traditional Chinese captions (zero AI clichés, zero guessing)
PHOTO_CAPTIONS = {
    # Ch.1 (24)
    "P001": "剛走進樹林步道，美美已經一路往前跑。",
    "P002": "弟弟張開雙手跟著衝，活力滿滿。",
    "P011": "樹下木造盪鞦韆，美美自在晃著的自然神情。",
    "P016": "山林小舖的動物派對雞蛋糕：兔子、貓頭鷹、青蛙、葉子、飛鼠、穿山甲一次排開。",
    "P017": "陽光大草坪，先幫姐弟拍張正面合照。",
    "P025": "鋪好野餐墊，弟弟馬上認真拆起寶可夢撲克牌。",
    "P033": "美美拿著雞蛋糕，歪頭笑得很開心。",
    "P035": "今天的移動補給站：塞滿水壺、餐盒跟裝備的白色推車。",
    "P040": "咬一口雞蛋糕再比個 YA。",
    "P048": "野餐墊上姐弟並排，弟弟使出招牌搞怪表情比 YA、美美在一旁甜笑。",
    "P054": "再補一張兩人同時看鏡頭的燦笑合照。",
    "P066": "玩牌玩到一半，弟弟突然仰頭搞怪大笑。",
    "P069": "市集裡拿到的 YUM YUM! 圓形木片編織吊飾。",
    "P070": "抬頭是整排高聳大樹，底下是一列白色市集帳篷。",
    "P079": "收好牌，美美牽著弟弟跨出野餐墊準備去探險。",
    "P093": "林間矮水泥圈變成天然平衡木，姐弟一前一後走得超穩。",
    "P104": "走完平衡木，弟弟乾脆整個人躺進正中央。",
    "P105": "美美張開雙手大笑著繞圈。",
    "P106": "「山林小舖」動物派對雞蛋糕攤車，上面畫滿麻布山林的小動物。",
    "P108": "兩個人面對面拉著手聊天。",
    "P109": "草坪上高高撐起的白色大天幕。",
    "P111": "再訪木造盪鞦韆，這次盪得更高，弟弟在旁邊看。",
    "P114": "媽媽在市集買的暖呼呼熱飲。",
    "P116": "美美勾著弟弟的手走回樹林大道。",

    # Ch.2 (12)
    "P117": "把市集買回來的野餐午餐攤開，三個人圍坐樹蔭下開動。",
    "P118": "擺滿整張野餐墊的市集午餐，在樹蔭下邊吹風邊吃好滿足。",
    "P120": "吃飽精神來了，美美突然在野餐墊上跳起《Bad》的抖胸。",
    "P121": "這張也是《Bad》抖胸連拍，瞇眼表情超好笑。",
    "P123": "野餐墊上美美和弟弟來張合照。",
    "P124": "準備玩沙前，弟弟先在牛仔褲外套上亮藍色印花玩沙褲、打起赤腳。",
    "P127": "正午的樹蔭草地，四周都是鋪野餐墊歇腳的人。",
    "P130": "媽媽散步經過園區裡的石獅。",
    "P131": "往樹冠抬頭看，松林筆直切開藍天。",
    "P133": "市集裡的「豪手藝・經典傳家刈包」立牌。",
    "P137": "趁孩子去探險，爸媽難得在樹林草地前自拍一張。",
    "P140": "媽媽拍下我們今天的樹下野餐基地。",

    # Ch.3 (12)
    "P143": "愛心沙坑開工！最左邊是美美、最右邊是弟弟，中間兩位是現場新認識的玩伴。",
    "P150": "埋頭挖沙的側臉，每個人都當成大工程在做。",
    "P156": "同一時間，媽媽在樹蔭野餐墊上難得放空微笑。",
    "P157": "樹影灑滿市集大道，逛街的人潮慢慢多了起來。",
    "P162": "野餐墊前擺著兩雙小鞋，媽媽邊吃邊看顧這頭。",
    "P168": "美美打赤腳踩著沙地走過來。",
    "P171": "弟弟直接趴在沙坑裡，腳上沾滿細沙還不忘比 YA。",
    "P173": "午後斜陽穿過樹葉灑下來，逆光裡的媽媽很放鬆。",
    "P180": "玩完沙排隊洗腳，媽媽在池邊幫忙開水沖乾淨。",
    "P191": "洗完腳回到野餐墊，媽媽在推車旁幫弟弟整理。",
    "P195": "收工回頭一看，整個愛心沙坑中間已被挖成一座小迷宮。",
    "P198": "近拍才發現，四個小朋友真的挖出好幾個互相貫通的地下沙洞。",

    # Ch.4 (14)
    "P208": "洗完腳脫掉玩沙褲，弟弟拿到一支甜筒冰淇淋笑得超開懷。",
    "P209": "木架市集街區，媽媽經過「野事 Yeshi」攤位。",
    "P212": "草地上的主視覺背板：《月光・山市集｜入山尋光》。",
    "P217": "在花藝背板前留下這趟最珍貴的一家四口全家福，美美和弟弟手上還各握著甜筒。",
    "P220": "媽媽抬頭拍下穿過高聳針葉林的午後星芒。",
    "P225": "走上林間步道，弟弟一路跨大步蹦跳。",
    "P227": "林道上停下來比個 YA。",
    "P229": "美美迎面跑來，背後一整片綠意。",
    "P232": "媽媽拉著推車，陪姐弟並肩漫步在山林步道。",
    "P234": "接著換弟弟主動接手，雙手抓住拉桿變身小小搬運工。",
    "P238": "整路彎著腰自己推白色推車，架勢十足。",
    "P248": "美美走在前頭、弟弟推著推車緊跟在後，兩道小小的背影走進高樹林道。",
    "P255": "在「子織 Baccabi'u」攤位前停下來看手作小物，攤主也笑著看鏡頭。",
    "P263": "午後暖逆光裡，美美接手推推車、媽媽牽著弟弟穿過市集長廊。",

    # Ch.5 (11)
    "P268": "走到秋冬荷花池畔，美美在池邊留影。",
    "P269": "媽媽蹲在池岸旁，陪弟弟拿小樹枝細看水邊。",
    "P274": "就在池邊枯草堆裡，姐弟跟新認識的玩伴一起眼尖發現這隻保護色小青蛙。",
    "P278": "三個小朋友並排蹲在草坡上，背影超有默契。",
    "P279": "下午四點出頭的黃金光線，把荷花池映成一面藍天與金樹冠的鏡子。",
    "P282": "美美、弟弟和戴眼鏡的新玩伴圍在大樹幹旁拿小樹枝研究，三個人同時笑開。",
    "P293": "媽媽側拍孩子們趴在池岸石塊上專心看水。",
    "P300": "回到市集「大山北月」攤位，鎖定柑橘大福跟柑橘香腸。",
    "P303": "大草坪撿到一顆大松果，弟弟高高舉著跑起來。",
    "P304": "跪在草皮上一手舉松果、一手比 YA。",
    "P308": "天色慢慢轉成淡藍微橘，草坪大天幕拉出乾淨的傍晚輪廓。",

    # Ch.6 (8)
    "P309": "市集木攤亮起暖黃燈泡，弟弟大口咬開大山北月的柑橘大福，露出滿滿橘子果肉。",
    "P310": "兩個人各自捧著柑橘大福吃得很滿足。",
    "P318": "天色轉暗後再點兩支剛烤好的柑橘香腸，姐弟在攤前開心合照。",
    "P319": "傍晚點燈後的松林市集，整排暖黃燈串亮起來特別迷人。",
    "P320": "坐在白色推車上大口啃香腸，弟弟翹腳舉香腸的樣子超有戲。",
    "P326": "燈下推車並肩吃香腸，兩張正臉都吃得津津有味。",
    "P328": "散場時間到，爸爸獨自拉著白色推車走往出口與停車場方向。",
    "P329": "離開前抬頭望向暮色天空，樹冠剪影正中央剛好框住一輪明亮圓月。",
}

VIDEO_CAPTIONS = {
    "V01": "早上進場，美美跟弟弟沿著陽光林蔭大道一路蹦跳往前。",
    "V05": "藍天、高樹與整排白色帳篷，把森林市集拉出開闊節奏。",
    "V06": "「味旅」鍋煮奶茶攤位，肉桂與香料杯擺得很精緻。",
    "V09": "樹蔭野餐墊上擺滿剛買回來的午餐與飲料。",
    "V10": "沙坑玩到一半，美美笑著一路跑向爸爸鏡頭。",
    "V12": "愛心沙坑近距離直擊：姐弟跟玩伴聯手開挖第二條貫通沙道。",
    "V13": "躺下來仰望午後樹冠，微風吹過枝葉輕輕搖曳。",
    "V14": "樹蔭下的木造盪鞦韆，美美一個人盪得超開心。",
    "V15": "林蔭大道上，弟弟對著媽媽鏡頭舉手擺出可愛姿勢。",
    "V16": "美美走在前頭、弟弟拉著白色推車跟在後面，很有出遊小隊的感覺。",
    "V17": "「不要嚇牠，你嚇牠就跑走了！」枯草堆裡發現野生小青蛙的現場對話。",
    "V21": "四個小朋友圍在荷花池石岸邊，全神貫注盯著水面。",
    "V26": "貼近荷花池岸，美美、弟弟和玩伴一起探頭觀察水中動靜。",
    "V27": "池畔弧形岸邊的安靜片刻，大家低頭看水看了好久。",
    "V28": "水面漂著一片大綠荷葉，倒映著藍天與淡淡漣漪。",
    "V30": "從荷花池對岸一路跑回來，美美跟弟弟迎面笑著衝向鏡頭。",
    "V31": "弟弟在草地上加速跑向爸爸鏡頭，跑近時臉超清楚。",
    "V32": "切開來能看到整瓣橘子的柑橘大福特寫。",
    "V33": "站在大山北月攤前，弟弟雙手捧著柑橘大福笑得眼睛彎彎。",
    "V34": "亮起燈串的市集走道，美美舉起剛烤好的柑橘香腸甜笑。",
    "V35": "弟弟也捧著自己的柑橘香腸，開心對鏡頭晃呀晃。",
    "V36": "傍晚收尾彩蛋：姐弟並肩坐在白色推車上大口吃香腸做表情。",
}

# Unified hand-drawn line SVG rubber stamps for 《尋光護照》 (100% consistent across all OS/devices)
STAMP_SVGS = {
    "ch1": '<svg class="stamp-svg" viewBox="0 0 36 36" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 22c0-6.5 4-11 9-11s9 4.5 9 11c0 4.2-3.8 7-9 7s-9-2.8-9-7Z"/><path d="M18 11c0-2.5 1.8-4 3.5-4M14.5 19.5h.01M21.5 19.5h.01M16.5 22.5l1.5 1.4 1.5-1.4"/></svg>',
    "ch2": '<svg class="stamp-svg" viewBox="0 0 36 36" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="10" width="24" height="17" rx="3.5"/><path d="M6 18h24M17 10v17"/><circle cx="11.5" cy="14" r="1.4"/><circle cx="23" cy="22.5" r="2"/></svg>',
    "ch3": '<svg class="stamp-svg" viewBox="0 0 36 36" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 28.5C18 28.5 7.5 22.2 7.5 14.8a5.8 5.8 0 0 1 10.5-3.4 5.8 5.8 0 0 1 10.5 3.4c0 7.4-10.5 13.7-10.5 13.7Z"/><path d="M13 18c2-1.8 8-1.8 10 0"/></svg>',
    "ch4": '<svg class="stamp-svg" viewBox="0 0 36 36" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="13" width="17" height="12" rx="2"/><path d="M26 15l3.5-5.5h3"/><circle cx="13" cy="28" r="2.2"/><circle cx="23" cy="28" r="2.2"/></svg>',
    "ch5": '<svg class="stamp-svg" viewBox="0 0 36 36" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12.5" cy="13.5" r="3"/><circle cx="23.5" cy="13.5" r="3"/><path d="M8.5 19.5c0-3.2 4.2-5.5 9.5-5.5s9.5 2.3 9.5 5.5c0 4.5-4.2 7.5-9.5 7.5s-9.5-3-9.5-7.5Z"/><path d="M13.5 21.5c2 1.6 7 1.6 9 0"/></svg>',
    "ch6": '<svg class="stamp-svg" viewBox="0 0 36 36" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="23.5" cy="11.5" r="4.5"/><path d="M12.5 28V15M8 22l4.5-7.5L17 22M6.5 26.5L12.5 18l6 8.5M23.5 28v-6M20 26.5l3.5-5 3.5 5"/></svg>',
}

# Highlights (main stream) + Pouch (expandable per chapter) = 81 photos exactly
# Focus Audio Videos (8 standalone) + 6s Boomerang Reels (14 horizontal filmstrip) = 22 videos exactly
CHAPTERS = [
    {
        "id": "ch1",
        "num": "01",
        "short": "入山尋光",
        "stamp_icon": "✦",
        "stamp_name": "山林雞蛋糕",
        "sky": "day",
        "time": "11:18 – 12:23",
        "title": "入山尋光・林蔭晨光與草地野餐",
        "note": "一走進北埔麻布山林的樹蔭大道，美美跟弟弟馬上往前衝。先盪一輪木造鞦韆、買了山林小舖的動物派對雞蛋糕，鋪開野餐墊拆寶可夢撲克牌，接著又把林間水泥圈當成平衡木玩了一整個早上。",
        "blocks": [
            ("pair", ["P001", "P002"]),
            ("trio", ["P011", "P016", "P017"]),
            ("pair", ["P025", "P048"]),
            ("hero_photo", ["P070"]),
            ("pair", ["P093", "P104"]),
            ("reel", ["V01", "V05", "V06"], "上午 6 秒動態拍立得膠捲（林蔭進場・市集帳篷・味旅奶茶）"),
        ],
        "pouch": ["P033", "P035", "P040", "P054", "P066", "P069", "P079", "P105", "P106", "P108", "P109", "P111", "P114", "P116"],
        "pouch_label": "展開上午草地與市集更多相片",
    },
    {
        "id": "ch2",
        "num": "02",
        "short": "樹下午餐",
        "stamp_icon": "✦",
        "stamp_name": "樹下野餐墊",
        "sky": "day",
        "time": "12:48 – 13:59",
        "title": "樹下野餐午餐與兩人偷閒時刻",
        "note": "中午回到樹蔭下攤開市集買來的野餐午餐，吃飽後美美突然在野餐墊上跳起《Bad》的抖胸逗笑大家。趁著孩子套上玩沙褲準備去探險，媽媽去附近晃了一圈，爸媽也在樹林草地前留下一張難得的雙人自拍。",
        "blocks": [
            ("pair", ["P117", "P118"]),
            ("reel", ["V09"], "正午樹蔭野餐墊 6 秒動態拍立得"),
            ("bad_flip", ["P120", "P121"]),
            ("pair", ["P123", "P124"]),
            ("pair", ["P131", "P137"]),
        ],
        "pouch": ["P127", "P130", "P133", "P140"],
        "pouch_label": "展開正午樹蔭與散步更多相片",
    },
    {
        "id": "ch3",
        "num": "03",
        "short": "愛心沙坑",
        "stamp_icon": "✦",
        "stamp_name": "愛心沙坑隧道",
        "sky": "day",
        "time": "13:50 – 15:01",
        "title": "愛心沙坑大工程 × 媽媽草地放空",
        "note": "套好玩沙褲、打起赤腳，美美和弟弟在愛心沙坑認識了兩位新玩伴，四個人埋頭開挖貫通地下隧道；媽媽則在樹蔭野餐墊上享受片刻放空。收工後一起在戶外洗腳池沖乾淨、脫掉玩沙褲，回頭一看才發現這座沙坑迷宮挖得有模有樣。",
        "blocks": [
            ("audio_single", ["V10"]),
            ("audio_wide", ["V12"]),
            ("pair", ["P143", "P150"]),
            ("pair", ["P156", "P171"]),
            ("reel", ["V13"], "午後躺看樹冠 6 秒動態拍立得"),
            ("pair", ["P180", "P191"]),
            ("sandpit_compare", ["P195", "P198"]),
        ],
        "pouch": ["P157", "P162", "P168", "P173"],
        "pouch_label": "展開午後沙坑與媽媽放空更多相片",
    },
    {
        "id": "ch4",
        "num": "04",
        "short": "全家福與推車",
        "stamp_icon": "✦",
        "stamp_name": "小小搬運工",
        "sky": "day",
        "time": "15:07 – 15:41",
        "title": "冰淇淋、全家福與小小搬運工",
        "note": "洗完腳立刻補上一支甜筒冰淇淋，接著在《月光・山市集》花藝背板前拍下這天最棒的一家四口全家福。沿著林間步道移動時，弟弟自告奮勇接手白色推車，一路認真推著走在美美後面。",
        "blocks": [
            ("audio_and_reel", ["V14"], ["V15"], "林蔭大道 6 秒動態拍立得"),
            ("pair", ["P208", "P212"]),
            ("hero_photo", ["P217"]),
            ("trio", ["P220", "P229", "P232"]),
            ("pair", ["P234", "P238"]),
            ("pair", ["P248", "P263"]),
            ("reel", ["V16"], "林蔭小隊出發 6 秒動態拍立得"),
        ],
        "pouch": ["P209", "P225", "P227", "P255"],
        "pouch_label": "展開林道與手作市集更多相片",
    },
    {
        "id": "ch5",
        "num": "05",
        "short": "荷花池找青蛙",
        "stamp_icon": "✦",
        "stamp_name": "枯草小青蛙",
        "sky": "golden",
        "time": "15:45 – 16:37",
        "title": "黃金時刻・荷花池找青蛙與撿松果",
        "note": "下午四點的斜陽把荷花池照成一面金色鏡子。姐弟和現場新認識的玩伴在池邊枯草堆裡眼尖找到一隻保護色小青蛙，又一起圍著大樹幹和池岸研究半天；離開池畔前，弟弟還在草坪撿到一顆大松果得意舉高高。",
        "blocks": [
            ("pair", ["P268", "P269"]),
            ("frog_feature", ["P274"], ["V17"]),
            ("audio_single", ["V21"]),
            ("pair", ["P279", "P282"]),
            ("audio_and_reel", ["V26"], ["V27", "V28"], "荷花池畔 6 秒動態拍立得（弧形石岸・大荷葉漣漪）"),
            ("audio_pair", ["V30", "V31"]),
            ("trio", ["P303", "P304", "P308"]),
        ],
        "pouch": ["P278", "P293", "P300"],
        "pouch_label": "展開荷花池與市集攤位更多相片",
    },
    {
        "id": "ch6",
        "num": "06",
        "short": "點燈與明月",
        "stamp_icon": "✦",
        "stamp_name": "樹梢明月",
        "sky": "twilight",
        "time": "16:43 – 17:14",
        "title": "市集點燈・橘子美食與樹梢明月",
        "note": "天色轉成藍調，整排松林市集亮起暖黃燈串。最後一站鎖定「大山北月」的柑橘大福與柑橘香腸，姐弟並肩坐在白色推車上吃得超滿足。走往出口前抬頭一看，樹冠之間剛好框住一輪圓月，替《月光・山市集》畫下最剛好的句點。",
        "blocks": [
            ("pair", ["P309", "P310"]),
            ("pair", ["P318", "P319"]),
            ("pair", ["P320", "P326"]),
            ("reel", ["V32", "V33", "V34", "V35", "V36"], "傍晚點燈 6 秒動態膠捲（柑橘大福 → 烤香腸 → 推車收尾）"),
            ("finale", ["P328", "P329"]),
        ],
        "pouch": [],
        "pouch_label": "",
    },
]

# Verify 100% coverage of all 81 photos and 22 videos without duplicates
placed_p = []
placed_v = []
for ch in CHAPTERS:
    for blk in ch["blocks"]:
        kind = blk[0]
        if kind in ("pair", "trio", "hero_photo", "finale", "bad_flip", "sandpit_compare"):
            placed_p.extend(blk[1])
        elif kind in ("reel", "audio_wide", "audio_single", "audio_pair"):
            placed_v.extend(blk[1])
        elif kind == "audio_and_reel":
            placed_v.extend(blk[1])
            placed_v.extend(blk[2])
        elif kind == "frog_feature":
            placed_p.extend(blk[1])
            placed_v.extend(blk[2])
    placed_p.extend(ch["pouch"])

assert len(placed_p) == 81 and set(placed_p) == set(PMAP.keys()), f"Photo mismatch: {len(placed_p)} vs {len(PMAP)}, diff={set(PMAP.keys())^set(placed_p)}"
assert len(placed_v) == 22 and set(placed_v) == set(VMAP.keys()), f"Video mismatch: {len(placed_v)} vs {len(VMAP)}, diff={set(VMAP.keys())^set(placed_v)}"

LB_INDEX = {pid: idx for idx, pid in enumerate(placed_p)}
TILT_CLASSES = ["tilt-l", "tilt-none", "tilt-r"]
TAPE_CLASSES = ["tape-amber", "tape-fir", "tape-cedar"]


def render_photo_card(pid: str, seed: int, featured: bool = False, extra_cls: str = "", show_caption: bool = True) -> str:
    p = PMAP[pid]
    cap = html.escape(PHOTO_CAPTIONS[pid])
    src_lbl = SRC_BADGE[p["source"]]
    is_couple = pid == "P137"
    tilt = "tilt-none" if (featured or is_couple) else TILT_CLASSES[seed % 3]
    tape = "tape-amber" if is_couple else TAPE_CLASSES[seed % 3]
    lb_i = LB_INDEX[pid]
    film_no = f"No.{lb_i + 1:02d}"
    cls = (
        f"polaroid reveal-card {tilt}"
        + (" polaroid-featured" if featured else "")
        + (" polaroid-couple" if is_couple else "")
        + (f" {extra_cls}" if extra_cls else "")
    )
    cap_html = f'<p class="polaroid-cap">{cap}</p>' if show_caption else ""
    couple_badge = '<span class="couple-ribbon" aria-hidden="true">✦ 難得兩人合影</span>' if is_couple else ""
    couple_extra = (
        """
          <div class="couple-actions">
            <button type="button" class="couple-keepsake-btn" id="coupleKeepsakeBtn" aria-pressed="false">
              <span class="couple-heart-ic" aria-hidden="true">♡</span>
              <span id="coupleKeepsakeText">珍藏兩人時刻</span>
            </button>
          </div>"""
        if is_couple
        else ""
    )
    couple_fx = '<span class="couple-sparkle-layer" id="coupleSparkleLayer" aria-hidden="true"></span>' if is_couple else ""
    return f"""
      <figure class="{cls}" data-lb-index="{lb_i}" data-pid="{pid}">
        <span class="washi-strip {tape}" aria-hidden="true"></span>{couple_badge}{couple_fx}
        <button type="button" class="polaroid-frame polaroid-trigger" aria-label="放大檢視：{cap}">
          <img src="{p['file']}" alt="{cap}" width="{p['width']}" height="{p['height']}" loading="lazy" decoding="async" />
        </button>
        <figcaption class="polaroid-meta">
          <div class="polaroid-meta-top">
            <span class="meta-left"><span class="meta-num">{film_no}</span><span class="meta-dot" aria-hidden="true">·</span><span class="meta-time">{p['time']}</span></span>
            <span class="meta-src">{src_lbl}</span>
          </div>
          {cap_html}{couple_extra}
        </figcaption>
      </figure>"""


def render_audio_video_card(vid: str, wide: bool = False, cinema_v17: bool = False) -> str:
    v = VMAP[vid]
    cap = html.escape(VIDEO_CAPTIONS[vid])
    src_lbl = SRC_BADGE[v["source"]]
    cls = "video-card reveal-card video-card-audio" + (" video-card-wide" if wide else "") + (" video-card-cinema" if cinema_v17 else "")
    is_port = v["orient"] != "landscape"
    frame_cls = "video-stage video-stage-port" if is_port else "video-stage video-stage-land"
    poster_bg_attr = f' data-poster-bg="{v["poster"]}"' if is_port else ""

    track_html = ""
    cinema_overlay = ""
    cinema_controls = ""
    transcript_strip = ""
    if cinema_v17 and v.get("vtt"):
        track_html = f'\n            <track kind="subtitles" srclang="zh-Hant" label="繁體中文" src="{v["vtt"]}" default />'
        cinema_overlay = """
          <div class="cinema-sub-layer" id="v17CinemaLayer" aria-live="polite">
            <div class="cinema-sub-pill" id="v17CinemaPill" data-empty="true">
              <span class="cinema-sub-row">
                <span class="cinema-sub-icon" aria-hidden="true">🐸</span>
                <span class="cinema-sub-text" id="v17CinemaText">點擊播放・同步顯示現場對話字幕</span>
              </span>
              <span class="cinema-sub-track" aria-hidden="true"><span class="cinema-sub-progress" id="v17SubProgress"></span></span>
            </div>
          </div>"""
        cinema_controls = """
          <button type="button" class="sub-toggle-btn" id="v17SubToggle" aria-pressed="true">字幕：開</button>"""
        cue_items = []
        for idx, c in enumerate(V17_CUES):
            cue_items.append(
                f'<button type="button" class="cue-chip" data-cue-idx="{idx}" data-seek="{c["start"]}">'
                f'<span class="cue-ts">{c["label"]}</span><span class="cue-txt">{html.escape(c["text"])}</span></button>'
            )
        transcript_strip = f"""
        <section class="cinema-transcript" id="v17Transcript" aria-label="青蛙對話時間軸台詞（點擊可跳至該秒）">
          <div class="cinema-transcript-hd">點擊任一句即可跳轉畫面</div>
          <div class="cinema-cue-list">{''.join(cue_items)}</div>
        </section>"""

    v_id_attr = ' id="v17Video"' if cinema_v17 else ""
    return f"""
      <article class="{cls}">
        <div class="video-card-head">
          <div class="video-badges">
            <span class="badge-audio">🔊 現場原音</span>
            <span class="meta-time">{v['time']} · {v['duration']:.0f}s · 60fps</span>
            <span class="meta-src">{src_lbl}</span>
          </div>{cinema_controls}
        </div>
        <div class="{frame_cls}"{poster_bg_attr}>
          <video{v_id_attr} controls playsinline preload="none" data-poster="{v['poster']}" width="{v['width']}" height="{v['height']}">
            <source src="{v['file']}" type="video/mp4" />{track_html}
          </video>{cinema_overlay}
        </div>
        <p class="video-cap">{cap}</p>{transcript_strip}
      </article>"""


def render_reel_strip(vids: list, heading: str) -> str:
    items = []
    for i, vid in enumerate(vids):
        v = VMAP[vid]
        cap = html.escape(VIDEO_CAPTIONS[vid])
        tilt = "reel-tilt-l" if i % 2 == 0 else "reel-tilt-r"
        items.append(f"""
          <article class="reel-card {tilt}">
            <div class="reel-sprockets" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
            <div class="reel-stage">
              <video controls muted loop playsinline preload="none" data-poster="{v['poster']}" width="{v['width']}" height="{v['height']}" class="reel-video">
                <source src="{v['file']}" type="video/mp4">
              </video>
            </div>
            <div class="reel-meta">
              <div class="reel-meta-top">
                <span class="badge-loop">↻ {v['duration']:.0f}s 動態拍立得</span>
                <span class="meta-time">{v['time']}</span>
              </div>
              <p class="reel-cap">{cap}</p>
            </div>
          </article>""")
    scroll_hint = '<span class="reel-hint">← 左右滑動看膠捲 →</span>' if len(vids) > 1 else ""
    single_cls = " is-single" if len(vids) == 1 else ""
    return f"""
      <div class="reel-band{single_cls}">
        <div class="reel-head">
          <span class="reel-title">🎞️ {html.escape(heading)}</span>
          {scroll_hint}
        </div>
        <section class="reel-track" tabindex="0" aria-label="{html.escape(heading)}">
          {''.join(items)}
        </section>
      </div>"""


def render_pin_note(title: str, body: str, tag: str, style: str = "brass", tilt: str = "note-tilt-r", extra_html: str = "", note_id: str = "") -> str:
    pin_el = (
        '<span class="brass-pin" aria-hidden="true"><span class="brass-pin-head"></span></span>'
        if style == "brass"
        else '<span class="washi-strip tape-amber note-washi" aria-hidden="true"></span>'
    )
    aria_attr = f' aria-labelledby="{note_id}"' if note_id else ""
    h3_id_attr = f' id="{note_id}"' if note_id else ""
    return f"""
      <div class="pin-note-wrap reveal-card {tilt}">
        <span class="pin-note-back" aria-hidden="true"></span>
        <aside class="pin-note"{aria_attr}>
          {pin_el}
          <div class="pin-note-tag">{html.escape(tag)}</div>
          <h3 class="pin-note-title"{h3_id_attr}>{html.escape(title)}</h3>
          <p class="pin-note-body">{html.escape(body)}</p>
          {extra_html}
        </aside>
      </div>"""


def render_bad_flip_block(p1_id: str, p2_id: str) -> str:
    p1, p2 = PMAP[p1_id], PMAP[p2_id]
    cap1 = html.escape(PHOTO_CAPTIONS[p1_id])
    cap2 = html.escape(PHOTO_CAPTIONS[p2_id])
    tm = p1["time"]
    film_rng = f"No.{LB_INDEX[p1_id] + 1:02d}–{LB_INDEX[p2_id] + 1:02d}"
    note = render_pin_note(
        "美美《Bad》抖胸二連拍",
        "吃飽飯在野餐墊上突然開啟唱跳模式，雙手一擺加上經典瞇眼表情，旁邊全場笑翻。點一下相片就能手動切換兩格，或是按「連拍抖胸」看動起來的樣子！",
        "野餐墊笑點便箋",
        style="brass",
        tilt="note-tilt-r",
        note_id="noteBadTitle",
        extra_html="""
        <div class="note-actions">
          <button type="button" class="craft-btn craft-btn-primary" id="badFlipBtn">👆 切換動作（1 / 2）</button>
          <button type="button" class="craft-btn" id="badDanceBtn" aria-pressed="false">💃 連拍抖胸</button>
        </div>""",
    )
    return f"""
      <div class="feature-split feature-bad">
        <div class="bad-stage-wrap">
          <div class="polaroid polaroid-featured tilt-l bad-card" id="badFlipCard" data-frame="0" data-time="{tm}">
            <span class="washi-strip tape-amber" aria-hidden="true"></span>
            <button type="button" class="bad-frame-box" id="badTapZone" aria-label="點擊切換美美 Bad 抖胸連拍兩格">
              <img src="{p1['file']}" alt="{cap1}" width="{p1['width']}" height="{p1['height']}" loading="lazy" decoding="async" class="bad-img bad-img-a is-active" />
              <img src="{p2['file']}" alt="{cap2}" width="{p2['width']}" height="{p2['height']}" loading="lazy" decoding="async" class="bad-img bad-img-b" />
              <span class="bad-frame-pill" id="badFramePill">第 1 格 · {tm}</span>
            </button>
            <div class="polaroid-meta">
              <div class="polaroid-meta-top">
                <span class="meta-left"><span class="meta-num">{film_rng}</span><span class="meta-dot" aria-hidden="true">·</span><span class="meta-time">{tm} · 兩格手翻動卡</span></span>
                <div class="bad-mini-links">
                  <button type="button" class="mini-lb-btn" data-open-lb="{LB_INDEX[p1_id]}">放大格 1</button>
                  <button type="button" class="mini-lb-btn" data-open-lb="{LB_INDEX[p2_id]}">放大格 2</button>
                </div>
              </div>
              <p class="polaroid-cap" id="badCapText">{cap1}</p>
            </div>
          </div>
        </div>
        <div class="feature-side-note">{note}</div>
      </div>"""


def render_sandpit_compare_block(p1_id: str, p2_id: str) -> str:
    p1, p2 = PMAP[p1_id], PMAP[p2_id]
    cap1 = html.escape(PHOTO_CAPTIONS[p1_id])
    cap2 = html.escape(PHOTO_CAPTIONS[p2_id])
    tm = p1["time"] if p1["time"] == p2["time"] else f"{p1['time']} – {p2['time']}"
    film_rng = f"No.{LB_INDEX[p1_id] + 1:02d}–{LB_INDEX[p2_id] + 1:02d}"
    note = render_pin_note(
        "愛心沙坑開箱成果",
        "四個小朋友埋頭挖了快一小時，遠看是整座愛心迷宮，蹲下來近看才發現底下真的打通了好幾條相連的地下沙洞。左右拉動滑桿，就能從全景拉開特寫看隧道！",
        "沙坑工程驗收單",
        style="washi",
        tilt="note-tilt-l",
        note_id="noteSandpitTitle",
        extra_html=f"""
        <div class="note-actions">
          <button type="button" class="craft-btn" data-compare-set="12">看全景</button>
          <button type="button" class="craft-btn craft-btn-primary" data-compare-set="50">對半開箱</button>
          <button type="button" class="craft-btn" data-compare-set="88">看隧道</button>
        </div>
        <div class="note-mini-row">
          <button type="button" class="mini-lb-btn" data-open-lb="{LB_INDEX[p1_id]}">放大全景照</button>
          <button type="button" class="mini-lb-btn" data-open-lb="{LB_INDEX[p2_id]}">放大隧道照</button>
        </div>""",
    )
    return f"""
      <div class="feature-split feature-sandpit">
        <div class="compare-polaroid polaroid polaroid-featured tilt-none">
          <span class="washi-strip tape-fir" aria-hidden="true"></span>
          <div class="compare-stage" id="sandCompare">
            <img src="{p1['file']}" alt="{cap1}" width="{p1['width']}" height="{p1['height']}" loading="lazy" class="compare-img compare-base">
            <img src="{p2['file']}" alt="{cap2}" width="{p2['width']}" height="{p2['height']}" loading="lazy" class="compare-img compare-top">
            <span class="compare-tag compare-tag-l">貫通隧道近拍</span>
            <span class="compare-tag compare-tag-r">愛心沙坑全景</span>
            <div class="compare-divider" aria-hidden="true">
              <span class="compare-knob">⇄</span>
            </div>
            <label class="sr-only" for="sandRange">拖曳檢視愛心沙坑全景與貫通隧道對比</label>
            <input type="range" id="sandRange" class="compare-range" min="4" max="96" value="52" aria-label="左右滑動對比愛心沙坑全景與貫通隧道" />
          </div>
          <div class="polaroid-meta">
            <div class="polaroid-meta-top">
              <span class="meta-left"><span class="meta-num">{film_rng}</span><span class="meta-dot" aria-hidden="true">·</span><span class="meta-time">{tm} · 左右拉動開箱</span></span>
              <span class="meta-src">爸爸手機</span>
            </div>
            <p class="polaroid-cap">從整座愛心沙坑全景拉開，直擊四個小朋友聯手挖通的地下隧道。</p>
          </div>
        </div>
        <div class="feature-side-note">{note}</div>
      </div>"""


def render_frog_feature_block(pid: str, vid: str) -> str:
    p = PMAP[pid]
    cap = html.escape(PHOTO_CAPTIONS[pid])
    film_no = f"No.{LB_INDEX[pid] + 1:02d}"
    quote_note = render_pin_note(
        "「不要嚇牠，你嚇牠就跑走了！」",
        "「牠剛才在水裡面跳耶！」「哪裡？」「這裡啦！這個應該是剛剛的第一隻！」——荷花池畔枯草堆裡，姐弟跟新認識的玩伴蹲成一排輕聲細語，連這段最真實的童言童語都原汁原味收進來了。",
        "池畔金句便箋",
        style="brass",
        tilt="note-tilt-r",
        note_id="noteFrogTitle",
    )
    frog_card = f"""
      <div class="polaroid polaroid-featured tilt-l frog-card">
        <span class="washi-strip tape-fir" aria-hidden="true"></span>
        <div class="frog-stage" id="frogStage" data-fx="47" data-fy="58" data-active="false" data-src="{p['file']}">
          <img src="{p['file']}" alt="{cap}" width="{p['width']}" height="{p['height']}" loading="lazy" decoding="async" class="frog-img" />
          <div class="frog-lens" id="frogLens" aria-hidden="true"></div>
          <div class="frog-ring" id="frogRing" aria-hidden="true">
            <span class="frog-ring-label">找到小青蛙！</span>
          </div>
        </div>
        <div class="polaroid-meta">
          <div class="polaroid-meta-top">
            <span class="meta-left"><span class="meta-num">{film_no}</span><span class="meta-dot" aria-hidden="true">·</span><span class="meta-time">{p['time']} · 枯草尋寶放大鏡</span></span>
            <div class="bad-mini-links">
              <button type="button" class="craft-btn craft-btn-sm" id="frogHintBtn" aria-pressed="false">🔍 聚焦小青蛙</button>
              <button type="button" class="mini-lb-btn" data-open-lb="{LB_INDEX[pid]}">看大圖</button>
            </div>
          </div>
          <p class="polaroid-cap">{cap}（在相片上滑動或按「聚焦小青蛙」可用 2.2 倍鏡近看保護色！）</p>
        </div>
      </div>"""
    v17_card = render_audio_video_card(vid, wide=False, cinema_v17=True)
    return f"""
      <div class="frog-showcase">
        <div class="frog-left-col">
          {frog_card}
          {quote_note}
        </div>
        <div class="frog-right-col">
          {v17_card}
        </div>
      </div>"""


def render_chapter(ch: dict) -> str:
    seed = int(ch["num"]) * 17
    parts = []
    for blk in ch["blocks"]:
        kind = blk[0]
        if kind == "pair":
            cards = "".join(render_photo_card(pid, seed + i) for i, pid in enumerate(blk[1]))
            parts.append(f'<div class="photo-grid grid-2">{cards}</div>')
            seed += len(blk[1])
        elif kind == "trio":
            cards = "".join(render_photo_card(pid, seed + i) for i, pid in enumerate(blk[1]))
            parts.append(f'<div class="photo-grid grid-3">{cards}</div>')
            seed += len(blk[1])
        elif kind == "hero_photo":
            parts.append(f'<div class="photo-solo">{render_photo_card(blk[1][0], seed, featured=True)}</div>')
            seed += 1
        elif kind == "finale":
            cards = "".join(
                render_photo_card(pid, seed + i, featured=(i == 1), extra_cls=("finale-moon" if i == 1 else "finale-dad"))
                for i, pid in enumerate(blk[1])
            )
            parts.append(f'<div class="photo-grid grid-finale">{cards}</div>')
            seed += len(blk[1])
        elif kind == "reel":
            parts.append(render_reel_strip(blk[1], blk[2]))
        elif kind == "audio_wide":
            parts.append(f'<div class="video-solo-wide">{render_audio_video_card(blk[1][0], wide=True)}</div>')
        elif kind == "audio_single":
            parts.append(f'<div class="video-solo-port">{render_audio_video_card(blk[1][0], wide=False)}</div>')
        elif kind == "audio_pair":
            cards = "".join(render_audio_video_card(v, wide=False) for v in blk[1])
            parts.append(f'<div class="video-grid-2">{cards}</div>')
        elif kind == "audio_and_reel":
            a_card = render_audio_video_card(blk[1][0], wide=False)
            r_heading = blk[3] if len(blk) > 3 else "6 秒動態拍立得"
            r_card = render_reel_strip(blk[2], r_heading)
            parts.append(f'<div class="audio-reel-split">{a_card}{r_card}</div>')
        elif kind == "bad_flip":
            parts.append(render_bad_flip_block(blk[1][0], blk[1][1]))
        elif kind == "sandpit_compare":
            parts.append(render_sandpit_compare_block(blk[1][0], blk[1][1]))
        elif kind == "frog_feature":
            parts.append(render_frog_feature_block(blk[1][0], blk[2][0]))

    pouch_html = ""
    if ch["pouch"]:
        pouch_cards = "".join(render_photo_card(pid, seed + i) for i, pid in enumerate(ch["pouch"]))
        pouch_id = f"pouch-{ch['id']}"
        pouch_html = f"""
        <div class="photo-pouch" data-pouch="{ch['id']}">
          <button type="button" class="pouch-toggle" aria-expanded="false" aria-controls="{pouch_id}">
            <span class="pouch-envelope" aria-hidden="true">🗂️</span>
            <span class="pouch-label">{html.escape(ch['pouch_label'])}</span>
            <span class="pouch-count">＋ {len(ch['pouch'])} 張相片</span>
            <span class="pouch-chevron" aria-hidden="true">▾</span>
          </button>
          <div class="pouch-drawer" id="{pouch_id}" hidden>
            <div class="photo-grid grid-pouch">{pouch_cards}</div>
          </div>
        </div>"""

    bokeh_html = '<canvas class="lantern-canvas" id="lanternCanvas" aria-hidden="true"></canvas>' if ch["id"] == "ch6" else ""
    twilight_cls = " chapter-twilight" if ch["sky"] == "twilight" else (" chapter-golden" if ch["sky"] == "golden" else "")
    divider_html = """
    <div class="pine-divider" aria-hidden="true">
      <span class="pine-line"></span>
      <svg class="pine-sprig" viewBox="0 0 88 26" width="88" height="26" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">
        <path d="M6 15 C26 14 54 13 82 11"/>
        <path d="M24 14 L18 6 M24 14 L22 22 M36 13.5 L31 4 M36 13.5 L34 23 M48 13 L44 4 M48 13 L47 22 M60 12 L57 5 M60 12 L60 20 M70 11.5 L68 6 M70 11.5 L72 18"/>
      </svg>
      <span class="pine-line"></span>
    </div>""" if ch["num"] != "01" else ""

    return f"""{divider_html}
    <section class="chapter{twilight_cls}" id="{ch['id']}" data-chapter="{ch['id']}" data-sky="{ch['sky']}" data-stamp-icon="{ch['stamp_icon']}" data-stamp-name="{ch['stamp_name']}">
      {bokeh_html}
      <div class="chapter-inner">
        <header class="chapter-head">
          <span class="chapter-watermark" aria-hidden="true">{ch['num']}</span>
          <div class="chapter-kicker">
            <span class="chapter-num">CH.{ch['num']}</span>
            <span class="chapter-time">{ch['time']}</span>
            <span class="chapter-stamp-pill" data-chapter-badge="{ch['id']}">{ch['stamp_icon']} {ch['stamp_name']}</span>
          </div>
          <h2 class="chapter-title">{html.escape(ch['title'])}</h2>
          <p class="chapter-lead">{html.escape(ch['note'])}</p>
        </header>
        <div class="chapter-body">
          {''.join(parts)}
        </div>
        {pouch_html}
      </div>
    </section>"""


def build_footprint_map() -> str:
    stops = [
        ("ch1", "01", "11:18", "入山尋光", "林蔭大道・雞蛋糕・野餐墊", 95, 195),
        ("ch2", "02", "12:48", "樹下午餐", "《Bad》抖胸・爸媽自拍", 248, 118),
        ("ch3", "03", "13:50", "愛心沙坑", "貫通隧道・草地放空", 412, 206),
        ("ch4", "04", "15:07", "全家福與推車", "甜筒・花藝背板・搬運工", 568, 120),
        ("ch5", "05", "15:45", "荷花池找青蛙", "黃金池面・保護色小青蛙", 726, 204),
        ("ch6", "06", "16:43", "點燈與明月", "柑橘美食・樹梢圓月", 884, 116),
    ]
    pins_svg = []
    pills_html = []
    for cid, num, tm, title, sub, cx, cy in stops:
        is_moon = cid == "ch6"
        fill = "#f0be52" if is_moon else "#1d4734"
        stroke = "#132030" if is_moon else "#f4f5ef"
        text_fill = "#132030" if is_moon else "#f4f5ef"
        pins_svg.append(f"""
          <a href="#{cid}" class="map-node" aria-label="前往第 {num} 站：{title}（{tm}）">
            <circle cx="{cx}" cy="{cy}" r="22" class="map-pin-halo" />
            <circle cx="{cx}" cy="{cy}" r="16" fill="{fill}" stroke="{stroke}" stroke-width="2.5" class="map-pin-dot" />
            <text x="{cx}" y="{cy + 5}" text-anchor="middle" fill="{text_fill}" font-size="12" font-weight="700">{num}</text>
            <text x="{cx}" y="{cy + 37}" text-anchor="middle" class="map-pin-title">{title}</text>
            <text x="{cx}" y="{cy + 54}" text-anchor="middle" class="map-pin-time">{tm}</text>
          </a>""")
        sub_html = "・".join(f'<span class="nw">{part}</span>' for part in sub.split("・"))
        pills_html.append(f"""
          <a href="#{cid}" class="map-stop-card{' map-stop-moon' if is_moon else ''}">
            <span class="map-stop-num">{num}</span>
            <span class="map-stop-text">
              <span class="map-stop-head"><strong>{title}</strong><span class="map-stop-time">{tm}</span></span>
              <small>{sub_html}</small>
            </span>
          </a>""")

    return f"""
    <section class="map-section" id="footprint-map" aria-labelledby="mapTitle">
      <div class="map-paper">
        <span class="washi-strip tape-fir map-washi-l" aria-hidden="true"></span>
        <span class="washi-strip tape-amber map-washi-r" aria-hidden="true"></span>
        <div class="map-head">
          <div>
            <div class="map-kicker">2026.11.22 · 北埔麻布山林 · 6 小時散步目錄</div>
            <h2 class="map-title" id="mapTitle">一日山林足跡手繪地圖</h2>
          </div>
          <p class="map-hint">點選任一站點，直接跳到當下的相片與現場動態</p>
        </div>
        <div class="map-canvas-wrap">
          <svg viewBox="0 0 980 280" class="map-svg" role="group" aria-label="麻布山林六個站點的手繪散步路線圖">
            <defs>
              <linearGradient id="skyWash" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stop-color="#e3ece2" stop-opacity="0.72" />
                <stop offset="72%" stop-color="#f2e7ce" stop-opacity="0.68" />
                <stop offset="100%" stop-color="#192a3d" stop-opacity="0.90" />
              </linearGradient>
              <linearGradient id="skyWashDark" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stop-color="#1f3128" stop-opacity="0.96" />
                <stop offset="68%" stop-color="#2c2a21" stop-opacity="0.95" />
                <stop offset="100%" stop-color="#142234" stop-opacity="0.98" />
              </linearGradient>
            </defs>
            <rect x="8" y="8" width="964" height="264" rx="18" fill="url(#skyWash)" class="map-bg-rect" />
            <!-- Decorative stylized fir trees, heart sandpit, lotus pond, lantern string & moon -->
            <g class="map-decor" opacity="0.58">
              <path d="M44 92 L58 58 L72 92 Z M52 74 L58 46 L64 74 Z" fill="#2d5f47" />
              <path d="M150 86 L166 48 L182 86 Z" fill="#2d5f47" />
              <path d="M312 240 L326 206 L340 240 Z" fill="#2d5f47" />
              <path d="M486 84 L500 50 L514 84 Z" fill="#2d5f47" />
              <path d="M634 242 L648 208 L662 242 Z" fill="#2d5f47" />
              <!-- Heart sandpit doodle -->
              <path d="M412 162 C402 150 384 156 388 172 C392 184 412 194 412 194 C412 194 432 184 436 172 C440 156 422 150 412 162 Z" fill="#d9c098" stroke="#8b6244" stroke-width="1.5" />
              <!-- Lotus pond ripple -->
              <ellipse cx="726" cy="156" rx="44" ry="18" fill="#6d998d" opacity="0.45" />
              <circle cx="714" cy="154" r="6" fill="#4f7c62" />
              <!-- Warm lantern dots & Moon -->
              <path d="M812 68 Q858 84 912 64" fill="none" stroke="#f0be52" stroke-width="1.5" stroke-dasharray="3 4" />
              <circle cx="834" cy="74" r="4" fill="#f7d176" />
              <circle cx="862" cy="76" r="4" fill="#f7d176" />
              <circle cx="892" cy="70" r="4" fill="#f7d176" />
              <circle cx="924" cy="54" r="14" fill="#f8e3a1" opacity="0.92" />
            </g>
            <!-- Dashed trail connecting the 6 stops -->
            <path d="M95 195 C158 195 192 118 248 118 C312 118 348 206 412 206 C478 206 504 120 568 120 C636 120 662 204 726 204 C792 204 824 116 884 116"
                  fill="none" stroke="#8b6244" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="7 8" class="map-trail" />
            {''.join(pins_svg)}
          </svg>
        </div>
        <div class="map-stop-grid">{''.join(pills_html)}</div>
      </div>
    </section>"""


def build_passport_section() -> str:
    slots = []
    for ch in CHAPTERS:
        slots.append(f"""
          <a href="#{ch['id']}" class="stamp-slot" data-stamp-slot="{ch['id']}">
            <div class="stamp-ring">
              <span class="stamp-icon-wrap" aria-hidden="true">{STAMP_SVGS[ch['id']]}</span>
              <span class="stamp-ch">CH.{ch['num']}</span>
              <span class="stamp-word">{ch['stamp_name']}</span>
            </div>
            <span class="stamp-state">尚未集章</span>
          </a>""")
    return f"""
    <section class="passport-section" id="passport" data-sky="day" aria-labelledby="passportTitle">
      <div class="passport-booklet">
        <span class="brass-pin passport-pin" aria-hidden="true"><span class="brass-pin-head"></span></span>
        <div class="passport-head">
          <div>
            <div class="passport-kicker">MOONLIGHT MOUNTAIN MARKET · 尋光集章卡</div>
            <h2 class="passport-title" id="passportTitle">🎟️ 麻布山林・尋光護照</h2>
            <p class="passport-desc">呼應現場看板的「尋光護照」：一路讀過六個章節，就會自動蓋滿六枚當日印章。</p>
          </div>
          <div class="passport-actions">
            <span class="passport-counter" id="passportCounter">已收集 0 / 6 枚</span>
            <button type="button" class="craft-btn craft-btn-sm" id="passportStampAll">✨ 一鍵蓋滿</button>
          </div>
        </div>
        <div class="stamp-grid">{''.join(slots)}</div>
      </div>
    </section>"""


def build_lightbox_data() -> str:
    items = []
    for pid in placed_p:
        p = PMAP[pid]
        items.append({
            "pid": pid,
            "src": p["file"],
            "w": p["width"],
            "h": p["height"],
            "time": p["time"],
            "srcLabel": SRC_BADGE[p["source"]],
            "caption": PHOTO_CAPTIONS[pid],
        })
    return json.dumps(items, ensure_ascii=False, separators=(",", ":"))


def build_html() -> str:
    nav_links = ['<a href="#footprint-map" class="nav-pill" data-nav="footprint-map">足跡地圖</a>']
    for ch in CHAPTERS:
        nav_links.append(f'<a href="#{ch["id"]}" class="nav-pill" data-nav="{ch["id"]}">{ch["num"]} {ch["short"]}</a>')
    nav_links.append('<a href="#passport" class="nav-pill" data-nav="passport">🎟️ 尋光護照</a>')

    chapters_html = "\n".join(render_chapter(ch) for ch in CHAPTERS)
    lb_json = build_lightbox_data()
    cues_json = json.dumps(V17_CUES, ensure_ascii=False, separators=(",", ":"))

    return f"""<!DOCTYPE html>
<html lang="zh-Hant" data-theme="light" data-sky="day" data-font-scale="normal">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="robots" content="noindex, nofollow" />
  <title>麻布山林｜月光・山市集記</title>
  <meta name="description" content="2026.11.22 友達麻布山林・入山尋光：六小時森林市集、愛心沙坑、荷花池找青蛙與樹梢明月的家庭紀錄。" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="https://vinceof36.github.io/mabu-forest-2026/" />
  <meta property="og:title" content="麻布山林｜月光・山市集記" />
  <meta property="og:description" content="2026.11.22 · 友達麻布山林・入山尋光，81 張光影與 22 段現場動態。" />
  <meta property="og:image" content="https://vinceof36.github.io/mabu-forest-2026/assets/og-cover.jpg" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link rel="preload" as="image" href="assets/photos/P070.webp" fetchpriority="high" />
  <link id="gfontSheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Noto+Sans+TC:wght@400;500;700&family=Noto+Serif+TC:wght@600;700;900&display=swap" rel="stylesheet" media="print" />
  <noscript><link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Noto+Sans+TC:wght@400;500;700&family=Noto+Serif+TC:wght@600;700;900&display=swap" rel="stylesheet" /></noscript>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='15' fill='%231d4734'/%3E%3Ccircle cx='21' cy='11' r='5' fill='%23f0be52'/%3E%3C/svg%3E">
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <a href="#mainContent" class="skip-link">跳至主要內容</a>

  <header class="site-header" id="siteHeader">
    <div class="header-inner">
      <a href="#top" class="brand" aria-label="麻布山林｜回到封面">
        <span class="brand-dot" aria-hidden="true"></span>
        <span class="brand-text">麻布山林</span>
      </a>
      <nav class="capsule-nav" id="capsuleNav" aria-label="章節快速導覽">
        {''.join(nav_links)}
      </nav>
      <div class="header-tools">
        <a href="#passport" class="passport-mini" id="passportMini" aria-label="前往尋光護照查看集章進度">
          <span aria-hidden="true">🎟️</span>
          <span id="passportMiniCount">0/6</span>
        </a>
        <button type="button" class="font-toggle" id="fontSizeToggle" data-font-toggle aria-pressed="false" aria-label="切換大字閱讀模式（標準或放大）" title="切換大字閱讀模式（標準／放大）">
          <span class="font-toggle-label" id="fontToggleLabel">A+</span>
        </button>
        <button type="button" class="theme-toggle" id="themeToggle" aria-label="切換深色或淺色閱讀模式" title="切換日／夜閱讀模式">
          <span class="theme-icon" id="themeIcon" aria-hidden="true">☾</span>
        </button>
      </div>
    </div>
    <div class="read-progress" aria-hidden="true"><span id="readProgressBar"></span></div>
  </header>

  <section class="hero" id="top" aria-label="封面">
    <div class="hero-media">
      <img src="assets/photos/P070.webp" alt="麻布山林高聳樹林與白色市集帳篷" width="1800" height="1350" fetchpriority="high" />
      <div class="hero-scrim" aria-hidden="true"></div>
    </div>
    <div class="hero-content">
      <div class="hero-badge">2026.11.22 · 友達麻布山林・入山尋光</div>
      <h1 class="hero-title"><span class="title-seg">麻布山林</span><span class="title-sep" aria-hidden="true">｜</span><span class="title-seg">月光・山市集記</span></h1>
      <p class="hero-sub"><span class="nw">從上午十一點走進林蔭晨光、</span><span class="nw">愛心沙坑開挖隧道、</span><span class="nw">荷花池畔找到保護色小青蛙，</span><span class="nw">一直到點起暖黃燈串與樹梢明月。</span></p>
      <div class="hero-stats">
        <span>🌲 6 小時山林漫步</span>
        <span>📷 81 張完整光影</span>
        <span>🎬 22 段現場動態</span>
      </div>
      <a href="#footprint-map" class="hero-cta">展開一日足跡 ↓</a>
    </div>
  </section>

  <main id="mainContent">
    {build_footprint_map()}
    {chapters_html}
    {build_passport_section()}
  </main>

  <footer class="site-footer">
    <div class="footer-inner">
      <p class="footer-title">麻布山林｜月光・山市集記</p>
      <p class="footer-meta">2026.11.22 · 新竹北埔 · 留給美美、弟弟、媽媽與爸爸的山林手帳</p>
      <a href="#top" class="back-top">回到封面 ↑</a>
    </div>
  </footer>

  <!-- Stamp earned toast -->
  <div class="stamp-toast" id="stampToast" role="status" aria-live="polite" hidden></div>

  <!-- Fullscreen Lightbox (supports all 81 photos including pouches, swipe & zoom) -->
  <div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="相片放大檢視" hidden>
    <div class="lb-backdrop" id="lbBackdrop"></div>
    <div class="lb-shell">
      <div class="lb-topbar">
        <span class="lb-counter" id="lbCounter">1 / 81</span>
        <div class="lb-actions">
          <button type="button" class="lb-btn" id="lbZoom" aria-label="切換放大檢視">放大</button>
          <button type="button" class="lb-btn" id="lbClose" aria-label="關閉檢視">✕ 關閉</button>
        </div>
      </div>
      <div class="lb-stage" id="lbStage">
        <button type="button" class="lb-arrow lb-prev" id="lbPrev" aria-label="上一張相片">‹</button>
        <div class="lb-img-wrap" id="lbImgWrap">
          <img id="lbImg" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt="" />
        </div>
        <button type="button" class="lb-arrow lb-next" id="lbNext" aria-label="下一張相片">›</button>
      </div>
      <div class="lb-caption-bar">
        <span class="lb-meta" id="lbMeta"></span>
        <p class="lb-cap" id="lbCap"></p>
      </div>
    </div>
  </div>

  <script id="lightbox-data" type="application/json">{lb_json}</script>
  <script id="v17-cues-data" type="application/json">{cues_json}</script>
  <script src="app.js" defer></script>
</body>
</html>
"""


STYLES_CSS = r"""/* ==========================================================================
   麻布山林｜月光・山市集記 — 方案 C「月光山林雙重奏」高質感紙本手帳樣式
   ========================================================================== */

:root {
  /* Palette C: Day (Fir-Mist Paper) */
  --bg: #f4f5ef;
  --bg-alt: #ebeede;
  --paper: #fffdf8;
  --paper-edge: rgba(29, 71, 52, 0.14);
  --ink: #1a2c23;
  --ink-soft: #43574b;
  --brand: #1d4734;
  --brand-soft: #2e664b;
  --cedar: #7e5333;
  --amber: #c78b14;
  --amber-glow: #f0be52;
  --header-bg: rgba(244, 245, 239, 0.88);
  --shadow-paper: 0 1px 2px rgba(20, 38, 28, 0.08), 0 10px 24px -8px rgba(20, 38, 28, 0.14);
  --shadow-3d: 0 2px 4px rgba(20, 38, 28, 0.09), 0 14px 28px -10px rgba(20, 38, 28, 0.22), inset 0 1px 0 rgba(255, 255, 255, 0.88);
  --note-bg: linear-gradient(155deg, #fffdf6 0%, #f6efe0 100%);
  --note-line: rgba(139, 98, 68, 0.11);
  --pouch-bg: #ebeede;
  --radius-card: 14px;
  --font-serif: "Noto Serif TC", "Songti TC", "PMingLiU", serif;
  --font-sans: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
}

/* 6-Hour Dynamic Sky Progression (Light Mode) */
html[data-theme="light"][data-sky="golden"] {
  --bg: #f6efe0;
  --bg-alt: #ede1c9;
  --header-bg: rgba(246, 239, 224, 0.90);
}
html[data-theme="light"][data-sky="twilight"] {
  --header-bg: rgba(19, 32, 48, 0.90);
}

/* Dark Mode: Warm Charcoal-Forest & Charcoal-Cream Card Stock */
html[data-theme="dark"] {
  --bg: #121a16;
  --bg-alt: #18231e;
  --paper: #1e2923;
  --paper-edge: rgba(236, 228, 208, 0.14);
  --ink: #f1ebdc;
  --ink-soft: #c2cabf;
  --brand: #9fd1b5;
  --brand-soft: #75b392;
  --cedar: #d6a479;
  --amber: #f0be52;
  --amber-glow: #f5cc70;
  --header-bg: rgba(18, 26, 22, 0.90);
  --shadow-paper: 0 2px 6px rgba(0, 0, 0, 0.35), 0 16px 32px -12px rgba(0, 0, 0, 0.55);
  --shadow-3d: 0 4px 10px rgba(0, 0, 0, 0.42), 0 18px 34px -10px rgba(0, 0, 0, 0.62), inset 0 1px 0 rgba(255, 248, 230, 0.10);
  --note-bg: linear-gradient(155deg, #25312a 0%, #1d2722 100%);
  --note-line: rgba(240, 190, 82, 0.08);
  --pouch-bg: #1a241f;
}

*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; overflow-x: clip; }
body {
  margin: 0;
  font-family: var(--font-sans);
  color: var(--ink);
  background-color: var(--bg);
  background-image:
    radial-gradient(circle at 15% 10%, rgba(223, 163, 40, 0.06), transparent 42%),
    radial-gradient(circle at 85% 30%, rgba(29, 71, 52, 0.05), transparent 45%);
  line-height: 1.72;
  line-break: strict;
  overflow-wrap: break-word;
  transition: background-color 0.7s ease, color 0.4s ease;
  overflow-x: clip;
  -webkit-font-smoothing: antialiased;
}
.nw { display: inline-block; }
h1, h2, h3, .hero-sub { text-wrap: balance; }
p, .polaroid-cap, .video-cap, .reel-cap, .pin-note-body, .chapter-lead, .passport-desc, .map-hint { text-wrap: pretty; }

/* Subtle fine-paper grain overlay */
body::before {
  content: "";
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 1;
  opacity: 0.032;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)' opacity='1'/%3E%3C/svg%3E");
}

.sr-only {
  position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
  overflow: hidden; clip: rect(0,0,0,0); white-space: nowrap; border: 0;
}
.skip-link {
  position: absolute; left: -9999px; top: 8px; z-index: 1000;
  background: var(--brand); color: #fff; padding: 8px 14px; border-radius: 999px;
  font-size: 0.88rem; text-decoration: none;
}
.skip-link:focus { left: 12px; }

/* ==========================================================================
   Sticky Header & Horizontal Scrollable Capsule Nav (All Devices)
   ========================================================================== */
.site-header {
  position: sticky;
  top: 0;
  z-index: 50;
  background: var(--header-bg);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border-bottom: 1px solid var(--paper-edge);
  transition: background-color 0.5s ease, border-color 0.5s ease;
}
html[data-theme="light"][data-sky="twilight"] .site-header {
  color: #f4ecd8;
  border-bottom-color: rgba(240, 190, 82, 0.25);
}
html[data-theme="light"][data-sky="twilight"] .brand { color: #f4ecd8; }
html[data-theme="light"][data-sky="twilight"] .nav-pill,
html[data-theme="light"][data-sky="twilight"] .passport-mini,
html[data-theme="light"][data-sky="twilight"] .font-toggle,
html[data-theme="light"][data-sky="twilight"] .theme-toggle {
  color: #f4ecd8;
  background: linear-gradient(180deg, rgba(38, 56, 78, 0.92) 0%, rgba(23, 37, 55, 0.94) 100%);
  border-color: rgba(240, 190, 82, 0.30);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.32), inset 0 1px 0 rgba(255, 240, 200, 0.16), inset 0 -1.5px 0 rgba(0, 0, 0, 0.38);
}
html[data-theme="light"][data-sky="twilight"] .nav-pill.is-active,
html[data-theme="light"][data-sky="twilight"] .font-toggle.is-active {
  background: linear-gradient(180deg, #f8d47b 0%, #dfa328 100%);
  color: #132030;
  border-color: #f5ce6e;
  box-shadow: 0 4px 14px rgba(240, 190, 82, 0.38), inset 0 1px 0 rgba(255, 252, 235, 0.85), inset 0 -2px 0 rgba(128, 82, 12, 0.35);
}

/* Elder-friendly A+ Font Scaling (Standard <-> Large) */
html[data-font-scale="large"] {
  font-size: 118.75%;
}
html[data-font-scale="large"] .site-header {
  font-size: 16px;
}
html[data-font-scale="large"] .nav-pill { font-size: 0.90rem; }
html[data-font-scale="large"] .passport-mini { font-size: 0.82rem; }
html[data-font-scale="large"] .hero-title { font-size: clamp(1.78rem, 4.8vw, 3.2rem); }
html[data-font-scale="large"] .chapter-bg-num { font-size: clamp(3.8rem, 9.5vw, 6.6rem); }

.header-inner {
  max-width: 1180px;
  margin: 0 auto;
  padding: 10px 14px;
  display: flex;
  align-items: center;
  gap: 10px;
}
.brand {
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  text-decoration: none;
  color: var(--ink);
  font-family: var(--font-serif);
  font-weight: 700;
  font-size: 0.98rem;
  letter-spacing: 0.04em;
}
.brand-dot {
  width: 10px; height: 10px; border-radius: 50%;
  background: radial-gradient(circle at 35% 30%, #f5d17a, #2e664b 75%);
  box-shadow: 0 0 0 3px rgba(29, 71, 52, 0.14), 0 1px 3px rgba(0, 0, 0, 0.25);
}

.capsule-nav {
  flex: 1 1 auto;
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 7px;
  overflow-x: auto;
  scrollbar-width: none;
  padding: 4px 14px 5px 3px;
  -webkit-overflow-scrolling: touch;
}
@media (max-width: 1080px) {
  .capsule-nav {
    -webkit-mask-image: linear-gradient(90deg, #000 0%, #000 90%, transparent 100%);
    mask-image: linear-gradient(90deg, #000 0%, #000 90%, transparent 100%);
  }
}
.capsule-nav::-webkit-scrollbar { display: none; }
.nav-pill {
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  padding: 6px 13px;
  border-radius: 999px;
  border: 1px solid rgba(29, 71, 52, 0.18);
  background: linear-gradient(180deg, rgba(255, 254, 249, 0.96) 0%, rgba(235, 238, 226, 0.92) 100%);
  color: var(--ink);
  text-decoration: none;
  font-size: 0.82rem;
  font-weight: 600;
  letter-spacing: 0.015em;
  white-space: nowrap;
  box-shadow:
    0 2px 5px rgba(20, 38, 28, 0.09),
    0 1px 1px rgba(20, 38, 28, 0.06),
    inset 0 1px 0 rgba(255, 255, 255, 0.95),
    inset 0 -1.5px 0 rgba(29, 71, 52, 0.14);
  transition: transform 0.18s ease, box-shadow 0.2s ease, border-color 0.2s ease, background 0.2s ease;
}
.nav-pill:hover {
  border-color: rgba(29, 71, 52, 0.42);
  transform: translateY(-1px);
  box-shadow:
    0 5px 12px rgba(20, 38, 28, 0.13),
    inset 0 1px 0 rgba(255, 255, 255, 1),
    inset 0 -1.5px 0 rgba(29, 71, 52, 0.18);
}
.nav-pill:active {
  transform: translateY(1px);
  box-shadow: 0 1px 2px rgba(20, 38, 28, 0.12), inset 0 1px 2px rgba(20, 38, 28, 0.14);
}
.nav-pill.is-active {
  background: linear-gradient(180deg, #2b6248 0%, #193e2d 100%);
  color: #f9faf5;
  border-color: #183a2a;
  box-shadow:
    0 5px 14px rgba(20, 56, 39, 0.30),
    inset 0 1px 0 rgba(190, 232, 206, 0.38),
    inset 0 -2px 0 rgba(9, 26, 18, 0.45);
}
html[data-theme="dark"] .nav-pill {
  background: linear-gradient(180deg, #27352e 0%, #1c2722 100%);
  border-color: rgba(236, 228, 208, 0.18);
  color: #e9e3d4;
  box-shadow:
    0 2px 6px rgba(0, 0, 0, 0.35),
    inset 0 1px 0 rgba(255, 248, 230, 0.12),
    inset 0 -1.5px 0 rgba(0, 0, 0, 0.45);
}
html[data-theme="dark"] .nav-pill:hover {
  border-color: rgba(159, 209, 181, 0.55);
}
html[data-theme="dark"] .nav-pill.is-active {
  background: linear-gradient(180deg, #b6e0c7 0%, #86bfa0 100%);
  color: #0e1e16;
  border-color: #c2e8d2;
  box-shadow:
    0 4px 14px rgba(134, 191, 160, 0.30),
    inset 0 1px 0 rgba(255, 255, 255, 0.72),
    inset 0 -2px 0 rgba(18, 48, 33, 0.35);
}

.header-tools {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  gap: 6px;
}
.passport-mini {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 5px 11px;
  border-radius: 999px;
  border: 1px solid rgba(199, 139, 20, 0.38);
  color: var(--ink);
  text-decoration: none;
  font-family: var(--font-mono);
  font-size: 0.78rem;
  font-weight: 700;
  background: linear-gradient(180deg, rgba(253, 244, 218, 0.95) 0%, rgba(242, 224, 178, 0.90) 100%);
  box-shadow: 0 2px 5px rgba(126, 83, 51, 0.14), inset 0 1px 0 rgba(255, 255, 255, 0.92), inset 0 -1.5px 0 rgba(145, 98, 24, 0.22);
  transition: transform 0.18s ease, box-shadow 0.2s ease;
}
.passport-mini:hover { transform: translateY(-1px); }
html[data-theme="dark"] .passport-mini {
  background: linear-gradient(180deg, #322c20 0%, #241f16 100%);
  border-color: rgba(240, 190, 82, 0.38);
  color: #f6e4b6;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.38), inset 0 1px 0 rgba(255, 232, 170, 0.16);
}
.font-toggle {
  min-width: 40px;
  height: 36px;
  padding: 0 9px;
  border-radius: 999px;
  border: 1px solid rgba(29, 71, 52, 0.20);
  background: linear-gradient(180deg, rgba(255, 254, 249, 0.96) 0%, rgba(235, 238, 226, 0.92) 100%);
  color: var(--ink);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-mono);
  font-size: 0.80rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  box-shadow: 0 2px 5px rgba(20, 38, 28, 0.10), inset 0 1px 0 rgba(255, 255, 255, 0.95), inset 0 -1.5px 0 rgba(29, 71, 52, 0.14);
  transition: transform 0.18s ease, border-color 0.2s ease, background 0.2s ease, color 0.2s ease;
}
.font-toggle:hover { border-color: var(--brand); transform: translateY(-1px); }
.font-toggle.is-active {
  background: linear-gradient(180deg, #2b6248 0%, #193e2d 100%);
  color: #f9faf5;
  border-color: #183a2a;
  box-shadow: 0 4px 12px rgba(20, 56, 39, 0.28), inset 0 1px 0 rgba(190, 232, 206, 0.38), inset 0 -2px 0 rgba(9, 26, 18, 0.42);
}
html[data-theme="dark"] .font-toggle {
  background: linear-gradient(180deg, #27352e 0%, #1c2722 100%);
  border-color: rgba(236, 228, 208, 0.18);
  color: #e9e3d4;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.38), inset 0 1px 0 rgba(255, 248, 230, 0.12);
}
html[data-theme="dark"] .font-toggle.is-active {
  background: linear-gradient(180deg, #b6e0c7 0%, #86bfa0 100%);
  color: #0e1e16;
  border-color: #c2e8d2;
  box-shadow: 0 4px 12px rgba(134, 191, 160, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.72);
}
.theme-toggle {
  width: 36px; height: 36px;
  border-radius: 999px;
  border: 1px solid rgba(29, 71, 52, 0.18);
  background: linear-gradient(180deg, rgba(255, 254, 249, 0.96) 0%, rgba(235, 238, 226, 0.92) 100%);
  color: var(--ink);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 0.98rem;
  box-shadow: 0 2px 5px rgba(20, 38, 28, 0.10), inset 0 1px 0 rgba(255, 255, 255, 0.95), inset 0 -1.5px 0 rgba(29, 71, 52, 0.14);
  transition: transform 0.18s ease, border-color 0.2s ease;
}
.theme-toggle:hover { border-color: var(--brand); transform: translateY(-1px); }
html[data-theme="dark"] .theme-toggle {
  background: linear-gradient(180deg, #27352e 0%, #1c2722 100%);
  border-color: rgba(236, 228, 208, 0.18);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.38), inset 0 1px 0 rgba(255, 248, 230, 0.12);
}

.read-progress {
  height: 2.5px;
  width: 100%;
  background: transparent;
}
.read-progress span {
  display: block;
  height: 100%;
  width: 0%;
  background: linear-gradient(90deg, #1d4734, #c78b14, #f0be52);
  transition: width 0.1s linear;
}

/* ==========================================================================
   Hero Cover
   ========================================================================== */
.hero {
  position: relative;
  min-height: min(86vh, 720px);
  display: grid;
  align-items: end;
  overflow: hidden;
  background: #132018;
}
.hero-media {
  position: absolute;
  inset: 0;
}
.hero-media img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center 42%;
  display: block;
  transform: scale(1.015);
}
.hero-scrim {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    to top,
    rgba(13, 27, 21, 0.88) 0%,
    rgba(15, 31, 24, 0.48) 46%,
    rgba(13, 27, 21, 0.22) 100%
  );
}
.hero-content {
  position: relative;
  z-index: 2;
  max-width: 960px;
  width: 100%;
  margin: 0 auto;
  padding: 56px 20px 44px;
  color: #f7f4ea;
}
.hero-badge {
  display: inline-block;
  padding: 6px 15px;
  border-radius: 999px;
  background: linear-gradient(180deg, rgba(28, 46, 66, 0.72) 0%, rgba(16, 28, 42, 0.80) 100%);
  border: 1px solid rgba(240, 190, 82, 0.55);
  color: #f8e3a8;
  font-size: 0.84rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 240, 195, 0.26);
}
.hero-title {
  margin: 14px 0 10px;
  font-family: var(--font-serif);
  font-size: clamp(2rem, 5.2vw, 3.5rem);
  font-weight: 900;
  line-height: 1.18;
  letter-spacing: 0.03em;
  text-shadow: 0 4px 24px rgba(0, 0, 0, 0.45);
}
.title-seg { display: inline-block; }
.hero-sub {
  margin: 0;
  max-width: 640px;
  font-size: clamp(0.95rem, 1.9vw, 1.08rem);
  color: rgba(247, 244, 234, 0.92);
}
.hero-stats {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 18px;
}
.hero-stats span {
  padding: 6px 13px;
  border-radius: 999px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.18) 0%, rgba(18, 32, 24, 0.42) 100%);
  border: 1px solid rgba(255, 245, 220, 0.28);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  font-size: 0.82rem;
  font-weight: 500;
  color: #fbf8ef;
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.24), inset 0 1px 0 rgba(255, 255, 255, 0.26);
}
.hero-cta {
  display: inline-flex;
  align-items: center;
  margin-top: 22px;
  padding: 11px 24px;
  border-radius: 999px;
  background: linear-gradient(180deg, #f8d47b 0%, #e4ab30 100%);
  color: #132030;
  font-weight: 800;
  font-size: 0.93rem;
  text-decoration: none;
  border: 1px solid #fae09c;
  box-shadow: 0 8px 22px rgba(0, 0, 0, 0.38), inset 0 1px 0 rgba(255, 253, 240, 0.88), inset 0 -2px 0 rgba(128, 82, 12, 0.35);
  transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease;
}
.hero-cta:hover { transform: translateY(-2px); filter: brightness(1.04); box-shadow: 0 12px 26px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 253, 240, 0.95); }

/* ==========================================================================
   Hand-Drawn 6-Stop Footprint Map (Below Hero)
   ========================================================================== */
.map-section {
  position: relative;
  z-index: 2;
  max-width: 1080px;
  margin: 34px auto 12px;
  padding: 0 16px;
}
.map-paper {
  position: relative;
  background: var(--paper);
  border: 1px solid var(--paper-edge);
  border-radius: 20px;
  padding: 24px 20px 20px;
  box-shadow: var(--shadow-3d);
}
.map-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-end;
  gap: 8px;
  margin-bottom: 14px;
}
.map-kicker {
  font-family: var(--font-mono);
  font-size: 0.78rem;
  color: var(--cedar);
  letter-spacing: 0.04em;
}
.map-title {
  margin: 3px 0 0;
  font-family: var(--font-serif);
  font-size: clamp(1.25rem, 2.8vw, 1.65rem);
  color: var(--ink);
}
.map-hint {
  margin: 0;
  font-size: 0.88rem;
  color: var(--ink-soft);
}
.map-canvas-wrap {
  width: 100%;
  overflow: hidden;
  border-radius: 16px;
}
.map-svg {
  width: 100%;
  height: auto;
  display: block;
}
.map-pin-halo { fill: rgba(240, 190, 82, 0.24); transition: r 0.25s ease; }
.map-node:hover .map-pin-halo { r: 27; }
.map-pin-title {
  font-family: var(--font-serif);
  font-size: 14.5px;
  font-weight: 700;
  fill: #1a2c23;
}
.map-pin-time {
  font-family: var(--font-mono);
  font-size: 12px;
  fill: #3d5246;
}
.map-node:last-child .map-pin-title { fill: #f8edd6; }
.map-node:last-child .map-pin-time { fill: #f0be52; }
html[data-theme="dark"] .map-bg-rect { fill: url(#skyWashDark); }
html[data-theme="dark"] .map-pin-title { fill: #f2ecde; }
html[data-theme="dark"] .map-pin-time { fill: #e6c982; }
html[data-theme="dark"] .map-trail { stroke: #c59b70; }

.map-stop-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  margin-top: 14px;
}
.map-stop-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 12px;
  border: 1px solid var(--paper-edge);
  background: var(--bg);
  text-decoration: none;
  color: var(--ink);
  transition: transform 0.2s ease, border-color 0.2s ease;
}
.map-stop-card:hover { transform: translateY(-2px); border-color: var(--brand); }
.map-stop-num {
  flex: 0 0 auto;
  width: 28px; height: 28px;
  border-radius: 50%;
  background: var(--brand);
  color: #f8f9f4;
  font-family: var(--font-mono);
  font-size: 0.78rem;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
html[data-theme="dark"] .map-stop-num { color: #102018; }
.map-stop-moon {
  background: #152538;
  color: #f4ecd8;
  border-color: rgba(240, 190, 82, 0.35);
}
.map-stop-moon .map-stop-num { background: #f0be52; color: #132030; }
.map-stop-moon small { color: #dfd4b0 !important; }
.map-stop-moon .map-stop-time { color: #f0be52; }
.map-stop-text { display: flex; flex-direction: column; min-width: 0; gap: 2px; }
.map-stop-head { display: flex; align-items: baseline; gap: 7px; flex-wrap: wrap; }
.map-stop-text strong { font-size: 0.90rem; line-height: 1.28; }
.map-stop-time { font-family: var(--font-mono); font-size: 0.78rem; font-weight: 600; color: var(--cedar); }
.map-stop-text small { font-size: 0.80rem; line-height: 1.42; color: var(--ink-soft); }

/* ==========================================================================
   Chapters & Sky Progression (Day -> Golden Hour -> Ch.6 Moonlight Indigo)
   ========================================================================== */
.chapter {
  position: relative;
  z-index: 2;
  padding: 52px 16px 46px;
  scroll-margin-top: 64px;
}
.chapter-inner {
  position: relative;
  z-index: 2;
  max-width: 1080px;
  margin: 0 auto;
}
.chapter-golden {
  background: linear-gradient(180deg, transparent 0%, rgba(235, 190, 108, 0.14) 22%, rgba(235, 190, 108, 0.16) 82%, transparent 100%);
}
html[data-theme="dark"] .chapter-golden {
  background: linear-gradient(180deg, transparent 0%, rgba(217, 149, 44, 0.08) 25%, rgba(217, 149, 44, 0.07) 80%, transparent 100%);
}

/* Ch.6 Moonlight Indigo Twilight */
.chapter-twilight {
  margin-top: 18px;
  background:
    radial-gradient(circle at 82% 8%, rgba(240, 190, 82, 0.16), transparent 36%),
    radial-gradient(circle at 18% 58%, rgba(240, 190, 82, 0.11), transparent 40%),
    linear-gradient(180deg, #1b2c40 0%, #132030 28%, #0f1a28 100%);
  color: #f4ecd8;
  border-top: 1px solid rgba(240, 190, 82, 0.25);
  overflow: hidden;
}
.chapter-twilight .chapter-num { background: #f0be52; color: #132030; }
.chapter-twilight .chapter-time { color: #f3d284; }
.chapter-twilight .chapter-stamp-pill { background: rgba(240, 190, 82, 0.14); border-color: rgba(240, 190, 82, 0.35); color: #f8e3a8; }
.chapter-twilight .chapter-title { color: #fbf5e6; }
.chapter-twilight .chapter-lead { color: #d8d5c8; }
.chapter-twilight .polaroid {
  background: #1b2b3e;
  border-color: rgba(240, 190, 82, 0.24);
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.38), 0 18px 36px -10px rgba(0, 0, 0, 0.58), inset 0 1px 0 rgba(255, 240, 200, 0.12);
}
.chapter-twilight .polaroid-cap,
.chapter-twilight .reel-cap { color: #f2ead8; }
.chapter-twilight .meta-time { color: #f0be52; }
.chapter-twilight .meta-src { color: #c7d1dc; background: rgba(255, 255, 255, 0.08); }
.chapter-twilight .reel-band { background: rgba(12, 21, 33, 0.58); border-color: rgba(240, 190, 82, 0.28); }
.chapter-twilight .reel-title { color: #f7dfb0; }
.chapter-twilight .reel-hint { color: #c9d2de; }
.chapter-twilight .reel-card { background: #1a2a3d; border-color: rgba(240, 190, 82, 0.22); }
.chapter-twilight .badge-loop { color: #f4d27e; }

.lantern-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 1;
}

/* Hand-drawn Botanical Pine-Twig Chapter Divider */
.pine-divider {
  position: relative;
  z-index: 2;
  max-width: 780px;
  margin: 8px auto -6px;
  padding: 0 24px;
  display: flex;
  align-items: center;
  gap: 14px;
  color: var(--cedar);
  opacity: 0.62;
}
.pine-line {
  flex: 1 1 auto;
  height: 1px;
  background: linear-gradient(90deg, transparent, currentColor, transparent);
}
.pine-sprig { flex: 0 0 auto; }

.chapter-head {
  position: relative;
  max-width: 780px;
  margin-bottom: 28px;
  padding-top: 6px;
}
.chapter-watermark {
  position: absolute;
  top: -22px;
  right: -8px;
  font-family: var(--font-serif);
  font-size: clamp(4.6rem, 11vw, 7.6rem);
  font-weight: 900;
  line-height: 1;
  letter-spacing: -0.04em;
  color: var(--brand);
  opacity: 0.085;
  pointer-events: none;
  user-select: none;
  z-index: 0;
}
.chapter-twilight .chapter-watermark { color: #f0be52; opacity: 0.12; }
.chapter-kicker {
  position: relative;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}
.chapter-num {
  padding: 3px 10px;
  border-radius: 999px;
  background: var(--brand);
  color: #f8f9f4;
  font-family: var(--font-mono);
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.06em;
}
html[data-theme="dark"] .chapter-num { color: #102018; }
.chapter-time {
  font-family: var(--font-mono);
  font-size: 0.84rem;
  color: var(--cedar);
  font-weight: 600;
}
.chapter-stamp-pill {
  padding: 2px 10px;
  border-radius: 999px;
  border: 1px dashed var(--paper-edge);
  background: var(--paper);
  font-size: 0.78rem;
  color: var(--ink-soft);
}
.chapter-title {
  position: relative;
  z-index: 1;
  margin: 0 0 8px;
  font-family: var(--font-serif);
  font-size: clamp(1.42rem, 3.2vw, 2.05rem);
  line-height: 1.28;
  color: var(--ink);
}
.chapter-lead {
  position: relative;
  z-index: 1;
  margin: 0;
  font-size: 0.98rem;
  color: var(--ink-soft);
}

.chapter-body {
  display: flex;
  flex-direction: column;
  gap: 26px;
}

/* ==========================================================================
   3D Tactile Polaroids (Recessed Matte Well + Film Stamp + Scroll Reveal)
   ========================================================================== */
.photo-grid {
  display: grid;
  gap: 20px;
  align-items: start;
}
.grid-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.grid-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.grid-pouch { grid-template-columns: repeat(auto-fill, minmax(235px, 1fr)); }
.grid-finale { grid-template-columns: minmax(0, 0.92fr) minmax(0, 1.15fr); align-items: center; }
.photo-solo { max-width: 820px; margin: 0 auto; width: 100%; }

.polaroid {
  --tilt: 0deg;
  position: relative;
  margin: 0;
  padding: 12px 12px 15px;
  background: var(--paper);
  border: 1px solid var(--paper-edge);
  border-radius: var(--radius-card);
  box-shadow: var(--shadow-3d);
  cursor: pointer;
  transform: rotate(var(--tilt));
  transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.28s ease, opacity 0.55s ease;
}
/* Lifted paper-curl shadow under bottom-right corner */
.polaroid::after {
  content: "";
  position: absolute;
  right: 12px;
  bottom: 7px;
  width: 58%;
  height: 16px;
  background: rgba(15, 28, 20, 0.18);
  filter: blur(8px);
  transform: rotate(2.2deg);
  z-index: -1;
  border-radius: 50%;
  pointer-events: none;
}
.tilt-l { --tilt: -0.85deg; }
.tilt-r { --tilt: 0.85deg; }
.tilt-none { --tilt: 0deg; }
.polaroid:hover, .polaroid:focus-visible {
  transform: rotate(0deg) translateY(-4px);
  box-shadow: 0 6px 14px rgba(15, 32, 22, 0.14), 0 22px 38px -12px rgba(15, 32, 22, 0.28);
  outline: none;
}
.polaroid:focus-visible {
  box-shadow: 0 0 0 3px var(--amber-glow);
}

/* Recessed Matte Photo Well */
.polaroid-frame {
  position: relative;
  display: block;
  width: 100%;
  padding: 0;
  border-radius: 8px;
  overflow: hidden;
  background: rgba(214, 206, 186, 0.28);
  border: 1px solid rgba(20, 38, 28, 0.12);
  box-shadow: inset 0 2px 6px rgba(14, 28, 20, 0.22), 0 1px 0 rgba(255, 255, 255, 0.88);
  cursor: pointer;
}
.polaroid-frame::after {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: 7px;
  box-shadow: inset 0 1px 4px rgba(0, 0, 0, 0.20);
  pointer-events: none;
}
html[data-theme="dark"] .polaroid-frame,
.chapter-twilight .polaroid-frame {
  background: rgba(255, 248, 230, 0.05);
  border-color: rgba(0, 0, 0, 0.45);
  box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.45), 0 1px 0 rgba(255, 245, 220, 0.10);
}
.polaroid-frame img {
  width: 100%;
  height: auto;
  display: block;
}

.polaroid-meta {
  padding: 10px 4px 0;
}
.polaroid-meta-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-bottom: 5px;
}
.meta-left {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.meta-num {
  font-family: var(--font-mono);
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  color: var(--brand);
  padding: 1px 6px;
  border-radius: 4px;
  border: 1px solid var(--paper-edge);
  background: var(--bg);
}
.chapter-twilight .meta-num {
  color: #f6d98a;
  background: rgba(240, 190, 82, 0.12);
  border-color: rgba(240, 190, 82, 0.30);
}
.meta-dot { opacity: 0.45; font-size: 0.78rem; }
.meta-time {
  font-family: var(--font-mono);
  font-size: 0.78rem;
  color: var(--cedar);
  font-weight: 600;
}
.meta-src {
  font-size: 0.78rem;
  color: var(--ink-soft);
  background: var(--bg-alt);
  padding: 2px 8px;
  border-radius: 999px;
}
.polaroid-cap {
  margin: 0;
  font-size: 0.90rem;
  line-height: 1.55;
  color: var(--ink);
}

/* Progressive-Enhancement Scroll Reveal (Respects Reduced Motion) */
html.has-reveal .reveal-card {
  opacity: 0;
  transform: translateY(14px) rotate(var(--tilt, 0deg));
  transition: transform 0.36s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.36s ease;
}
html.has-reveal .reveal-card.is-revealed {
  opacity: 1;
  transform: translateY(0) rotate(var(--tilt, 0deg));
}
html.has-reveal .polaroid.is-revealed:hover,
html.has-reveal .polaroid.is-revealed:focus-visible {
  transform: rotate(0deg) translateY(-4px);
}
html.has-reveal .pin-note-wrap.is-revealed:hover {
  transform: rotate(0deg) translateY(-3px);
}

/* Translucent Washi Tape Strips */
.washi-strip {
  position: absolute;
  top: -10px;
  left: 50%;
  transform: translateX(-50%) rotate(-1.8deg);
  width: 72px;
  height: 20px;
  border-radius: 2px;
  opacity: 0.84;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.12);
  pointer-events: none;
  z-index: 3;
}
.tape-amber { background: repeating-linear-gradient(45deg, rgba(232, 184, 78, 0.78), rgba(232, 184, 78, 0.78) 6px, rgba(242, 206, 118, 0.72) 6px, rgba(242, 206, 118, 0.72) 12px); }
.tape-fir { background: repeating-linear-gradient(-45deg, rgba(61, 114, 86, 0.72), rgba(61, 114, 86, 0.72) 6px, rgba(94, 148, 118, 0.66) 6px, rgba(94, 148, 118, 0.66) 12px); }
.tape-cedar { background: repeating-linear-gradient(45deg, rgba(162, 116, 78, 0.74), rgba(162, 116, 78, 0.74) 6px, rgba(188, 144, 106, 0.68) 6px, rgba(188, 144, 106, 0.68) 12px); }
.map-paper .map-washi-l { top: -11px; left: 28px; right: auto; transform: rotate(-4deg); }
.map-paper .map-washi-r { top: -11px; left: auto; right: 28px; transform: rotate(3.5deg); }

/* ==========================================================================
   3D Double-Stacked Debossed Pinned Note Cards (Brass Pushpin / Washi)
   ========================================================================== */
.pin-note-wrap {
  --tilt: 0deg;
  position: relative;
  transform: rotate(var(--tilt));
  transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.36s ease;
}
.pin-note-wrap:hover { transform: rotate(0deg) translateY(-3px); }
.note-tilt-r { --tilt: 1.0deg; }
.note-tilt-l { --tilt: -1.0deg; }

/* True sibling stacked bottom cardstock sheet strictly behind .pin-note */
.pin-note-back {
  position: absolute;
  inset: 0;
  border-radius: 14px;
  background: linear-gradient(155deg, #efe6d2 0%, #e4d8be 100%);
  border: 1px solid rgba(126, 83, 51, 0.24);
  transform: rotate(-2.2deg) translate(-4px, 5px);
  box-shadow: 0 8px 20px rgba(18, 30, 22, 0.16);
  z-index: 0;
  pointer-events: none;
}
html[data-theme="dark"] .pin-note-back {
  background: linear-gradient(155deg, #1a241f 0%, #141c18 100%);
  border-color: rgba(240, 190, 82, 0.16);
  box-shadow: 0 10px 24px rgba(0, 0, 0, 0.48);
}

.pin-note {
  position: relative;
  z-index: 1;
  padding: 28px 24px 24px;
  border-radius: 14px;
  background: var(--note-bg);
  background-image:
    repeating-linear-gradient(transparent, transparent 27px, var(--note-line) 28px),
    var(--note-bg);
  border: 1px solid rgba(126, 83, 51, 0.24);
  box-shadow:
    var(--shadow-3d),
    inset 0 0 0 6px rgba(255, 253, 246, 0.72),
    inset 0 0 0 7px rgba(126, 83, 51, 0.20);
}
html[data-theme="dark"] .pin-note {
  border-color: rgba(240, 190, 82, 0.22);
  box-shadow:
    var(--shadow-3d),
    inset 0 0 0 6px rgba(30, 41, 35, 0.72),
    inset 0 0 0 7px rgba(240, 190, 82, 0.20);
}

/* 3D Metallic Brass Pushpin with Cast Shadow */
.brass-pin {
  position: absolute;
  top: -10px;
  left: 50%;
  transform: translateX(-50%);
  width: 24px;
  height: 24px;
  z-index: 4;
}
.brass-pin::before {
  content: "";
  position: absolute;
  top: 10px;
  left: 7px;
  width: 18px;
  height: 10px;
  border-radius: 50%;
  background: rgba(12, 22, 16, 0.34);
  filter: blur(2.5px);
  transform: rotate(20deg);
}
.brass-pin-head {
  position: relative;
  display: block;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: radial-gradient(circle at 34% 30%, #fff0bd 0%, #dfa328 38%, #8f5c18 82%, #4a2e08 100%);
  box-shadow: inset 0 -2px 3px rgba(0, 0, 0, 0.32), 0 3px 5px rgba(0, 0, 0, 0.35);
}
.pin-note-tag {
  display: inline-block;
  padding: 2px 9px;
  border-radius: 999px;
  background: rgba(29, 71, 52, 0.10);
  color: var(--brand);
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  margin-bottom: 8px;
}
.pin-note-title {
  margin: 0 0 8px;
  font-family: var(--font-serif);
  font-size: 1.15rem;
  line-height: 1.35;
  color: var(--ink);
}
.pin-note-body {
  margin: 0;
  font-size: 0.92rem;
  color: var(--ink-soft);
}
.note-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 14px;
}
.note-mini-row {
  display: flex;
  gap: 10px;
  margin-top: 10px;
}

.craft-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 7px 14px;
  border-radius: 999px;
  border: 1px solid var(--paper-edge);
  background: var(--paper);
  color: var(--ink);
  font-family: var(--font-sans);
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.08);
  transition: transform 0.16s ease, border-color 0.2s ease, background-color 0.2s ease;
}
.craft-btn:hover { border-color: var(--brand); transform: translateY(-1px); }
.craft-btn-primary {
  background: var(--brand);
  color: #f8f9f4;
  border-color: var(--brand);
}
html[data-theme="dark"] .craft-btn-primary { color: #102018; }
.craft-btn-sm { padding: 4px 11px; font-size: 0.78rem; }
.mini-lb-btn {
  border: none;
  background: transparent;
  color: var(--brand);
  font-size: 0.78rem;
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 3px;
  cursor: pointer;
  padding: 2px 4px;
}

/* ==========================================================================
   Special Interactive Feature Cards (Bad Flip, Sandpit Compare, Frog Magnifier)
   ========================================================================== */
.feature-split {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
  gap: 24px;
  align-items: center;
}
.feature-bad .bad-stage-wrap { max-width: 440px; margin: 0 auto; width: 100%; }
.bad-card { cursor: default; }
.bad-frame-box {
  position: relative;
  display: block;
  width: 100%;
  padding: 0;
  border: 1.5px solid rgba(29, 71, 52, 0.24);
  background: var(--bg-alt);
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  user-select: none;
  box-shadow: inset 0 1px 4px rgba(20, 38, 28, 0.14), 0 1px 3px rgba(20, 38, 28, 0.08);
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
.bad-frame-box:hover {
  border-color: var(--brand);
  box-shadow: 0 3px 10px rgba(29, 71, 52, 0.18);
}
.bad-img {
  width: 100%;
  height: auto;
  display: block;
}
.bad-img-b {
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.14s ease;
}
.bad-card[data-frame="1"] .bad-img-b { opacity: 1; }
.bad-frame-pill {
  position: absolute;
  bottom: 10px;
  right: 10px;
  padding: 4px 10px;
  border-radius: 999px;
  background: rgba(19, 32, 48, 0.78);
  color: #fbf7ec;
  font-family: var(--font-mono);
  font-size: 0.78rem;
  backdrop-filter: blur(6px);
  -webkit-backdrop-filter: blur(6px);
}
.bad-mini-links { display: flex; align-items: center; gap: 6px; }

/* Sandpit Compare Slider (Exact 4:3 — zero image distortion!) */
.compare-polaroid { cursor: default; }
.compare-stage {
  --split: 52%;
  position: relative;
  border-radius: 8px;
  overflow: hidden;
  user-select: none;
  touch-action: pan-y;
}
.compare-img {
  width: 100%;
  height: auto;
  display: block;
}
.compare-top {
  position: absolute;
  inset: 0;
  clip-path: inset(0 calc(100% - var(--split, 52%)) 0 0);
}
.compare-divider {
  position: absolute;
  top: 0;
  bottom: 0;
  left: var(--split, 52%);
  width: 2.5px;
  background: #fffdf6;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.45);
  transform: translateX(-50%);
  pointer-events: none;
}
.compare-knob {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: #1d4734;
  color: #fffdf6;
  border: 2.5px solid #fffdf6;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.92rem;
  font-weight: 700;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.38);
}
.compare-tag {
  position: absolute;
  top: 10px;
  padding: 3px 10px;
  border-radius: 999px;
  background: rgba(19, 32, 48, 0.74);
  color: #fbf7ec;
  font-size: 0.75rem;
  font-weight: 600;
  backdrop-filter: blur(6px);
  -webkit-backdrop-filter: blur(6px);
  pointer-events: none;
}
.compare-tag-l { left: 10px; }
.compare-tag-r { right: 10px; }
.compare-range {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: ew-resize;
  margin: 0;
}

/* Ch.5 Frog Spotlight Magnifier + V17 Cinema Subtitle Showcase */
.frog-showcase {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.92fr);
  gap: 24px;
  align-items: start;
}
.frog-left-col {
  display: flex;
  flex-direction: column;
  gap: 22px;
}
.frog-card { cursor: default; }
.frog-stage {
  position: relative;
  border-radius: 8px;
  overflow: hidden;
  cursor: crosshair;
}
.frog-img {
  width: 100%;
  height: auto;
  display: block;
}
.frog-lens {
  position: absolute;
  width: 126px;
  height: 126px;
  border-radius: 50%;
  border: 3px solid #f0be52;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45), inset 0 0 0 2px rgba(255, 255, 255, 0.55);
  background-repeat: no-repeat;
  pointer-events: none;
  opacity: 0;
  transform: translate(-50%, -50%) scale(0.85);
  transition: opacity 0.18s ease, transform 0.18s ease;
  z-index: 3;
}
#frogLens {
  background-image: url('assets/photos/P274.webp');
}
.frog-stage[data-active="true"] .frog-lens {
  opacity: 1;
  transform: translate(-50%, -50%) scale(1);
}
.frog-ring {
  position: absolute;
  width: 78px;
  height: 78px;
  border-radius: 50%;
  border: 2.5px dashed #f0be52;
  box-shadow: 0 0 0 4px rgba(29, 71, 52, 0.35);
  transform: translate(-50%, -50%);
  pointer-events: none;
  opacity: 0;
  transition: opacity 0.25s ease;
  z-index: 4;
}
#frogRing {
  left: 47%;
  top: 58%;
}
.frog-stage.show-hint .frog-ring { opacity: 1; }
.frog-ring-label {
  position: absolute;
  top: -58px;
  left: 50%;
  transform: translateX(-50%);
  white-space: nowrap;
  padding: 3px 10px;
  border-radius: 999px;
  background: #132030;
  color: #f8dfa0;
  border: 1px solid rgba(240, 190, 82, 0.55);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.38);
  font-size: 0.78rem;
  font-weight: 700;
}

/* ==========================================================================
   Videos: Focus Audio Cards + Cinema Glass Subtitles + 6s Filmstrip Reels
   ========================================================================== */
.video-solo-wide { max-width: 820px; margin: 0 auto; width: 100%; }
.video-solo-port { max-width: 440px; margin: 0 auto; width: 100%; }
.video-grid-2 {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
  align-items: start;
}
.audio-reel-split {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 20px;
  align-items: start;
}

.video-card {
  background: var(--paper);
  border: 1px solid var(--paper-edge);
  border-radius: 16px;
  padding: 13px;
  box-shadow: var(--shadow-3d);
}
.video-card-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}
.video-badges {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 7px;
}
.badge-audio {
  padding: 3px 9px;
  border-radius: 999px;
  background: var(--brand);
  color: #f8f9f4;
  font-size: 0.78rem;
  font-weight: 700;
}
html[data-theme="dark"] .badge-audio { color: #102018; }
.sub-toggle-btn {
  padding: 4px 11px;
  border-radius: 999px;
  border: 1px solid rgba(240, 190, 82, 0.55);
  background: #132030;
  color: #f8e3a8;
  font-size: 0.76rem;
  font-weight: 700;
  cursor: pointer;
}
.sub-toggle-btn[aria-pressed="false"] {
  background: var(--bg-alt);
  color: var(--ink-soft);
  border-color: var(--paper-edge);
}

.video-stage {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  background: #0d1411;
  display: flex;
  justify-content: center;
  align-items: center;
}
.video-stage video {
  display: block;
  max-width: 100%;
  height: auto;
}
.video-stage-land video { width: 100%; aspect-ratio: 16 / 9; }
.video-stage-port {
  isolation: isolate;
}
.video-stage-port::before {
  content: "";
  position: absolute;
  inset: -18px;
  background-image: var(--poster-bg, none);
  background-size: cover;
  background-position: center;
  filter: blur(22px) brightness(0.46) saturate(1.12);
  transform: scale(1.08);
  z-index: 0;
  pointer-events: none;
}
.video-stage-port video {
  position: relative;
  z-index: 1;
  width: auto;
  max-width: 100%;
  max-height: 540px;
  object-fit: contain;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.36);
}

.video-cap {
  margin: 10px 4px 0;
  font-size: 0.90rem;
  color: var(--ink);
}

/* Cinema Glass Subtitle Pill Overlay for V17 (Style A: Sculpted Warm Gold Glass + Progress Bar) */
.cinema-sub-layer {
  position: absolute;
  left: 10px;
  right: 10px;
  bottom: 66px;
  display: flex;
  justify-content: center;
  pointer-events: none;
  z-index: 4;
}
.cinema-sub-layer.is-hidden { display: none; }
.cinema-sub-pill {
  position: relative;
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  max-width: 94%;
  padding: 8px 18px 9px;
  border-radius: 16px;
  overflow: hidden;
  background: linear-gradient(180deg, rgba(20, 34, 49, 0.88) 0%, rgba(11, 20, 30, 0.92) 100%);
  border: 1px solid rgba(240, 190, 82, 0.56);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  color: #fdf9ee;
  font-family: var(--font-serif);
  font-size: clamp(0.90rem, 2vw, 1.04rem);
  font-weight: 600;
  letter-spacing: 0.045em;
  line-height: 1.4;
  text-shadow: 0 1px 6px rgba(0, 0, 0, 0.65);
  box-shadow: 0 10px 26px rgba(0, 0, 0, 0.44), inset 0 1px 0 rgba(255, 240, 195, 0.28);
  transition: opacity 0.22s ease, transform 0.22s ease;
}
.cinema-sub-row {
  display: inline-flex;
  align-items: center;
  gap: 7px;
}
.cinema-sub-track {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  height: 2.5px;
  background: rgba(240, 190, 82, 0.16);
}
.cinema-sub-progress {
  display: block;
  height: 100%;
  width: 0%;
  background: linear-gradient(90deg, #dfa328, #fae096);
  box-shadow: 0 0 8px rgba(240, 190, 82, 0.75);
  transition: width 0.14s linear;
}
@keyframes cueFloatIn {
  from { opacity: 0.4; transform: translateY(4px); }
  to { opacity: 1; transform: translateY(0); }
}
.cinema-sub-pill.is-cue-pulse { animation: cueFloatIn 0.24s ease-out; }
.cinema-sub-pill[data-empty="true"] {
  opacity: 0.84;
  font-family: var(--font-sans);
  font-size: 0.80rem;
}
.cinema-transcript {
  margin-top: 12px;
  padding-top: 10px;
  border-top: 1px dashed var(--paper-edge);
}
.cinema-transcript-hd {
  font-size: 0.75rem;
  color: var(--ink-soft);
  margin-bottom: 7px;
}
.cinema-cue-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.cue-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--paper-edge);
  background: var(--bg);
  color: var(--ink);
  font-size: 0.78rem;
  cursor: pointer;
  transition: all 0.18s ease;
}
.cue-chip:hover { border-color: var(--brand); }
.cue-chip.is-current {
  background: #132030;
  color: #f8e3a8;
  border-color: #f0be52;
}
.cue-ts { font-family: var(--font-mono); font-size: 0.76rem; opacity: 0.78; }

/* Horizontal Filmstrip Reel for 6s Silent Boomerang Polaroids */
.reel-band {
  background: var(--bg-alt);
  border: 1px solid var(--paper-edge);
  border-radius: 18px;
  padding: 16px;
}
.reel-band.is-single {
  max-width: 340px;
  width: 100%;
  margin: 0 auto;
}
.reel-band.is-single .reel-head {
  justify-content: center;
  text-align: center;
}
.reel-band.is-single .reel-track {
  justify-content: center;
  overflow-x: visible;
}
.reel-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}
.reel-title {
  font-family: var(--font-serif);
  font-size: 0.96rem;
  font-weight: 700;
  color: var(--ink);
}
.reel-hint {
  font-size: 0.78rem;
  color: var(--ink-soft);
}
.reel-track {
  display: flex;
  gap: 16px;
  overflow-x: auto;
  scroll-snap-type: x mandatory;
  padding: 6px 4px 10px;
  -webkit-overflow-scrolling: touch;
}
.reel-card {
  flex: 0 0 236px;
  scroll-snap-align: start;
  background: var(--paper);
  border: 1px solid var(--paper-edge);
  border-radius: 14px;
  padding: 9px 10px 12px;
  box-shadow: var(--shadow-paper);
  transition: transform 0.22s ease;
}
.reel-tilt-l { transform: rotate(-0.6deg); }
.reel-tilt-r { transform: rotate(0.6deg); }
.reel-card:hover { transform: rotate(0deg) translateY(-2px); }
.reel-sprockets {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
  padding: 0 4px;
}
.reel-sprockets span {
  width: 18px; height: 5px; border-radius: 2px;
  background: var(--paper-edge);
}
.reel-stage {
  border-radius: 8px;
  overflow: hidden;
  background: #0d1411;
}
.reel-video {
  width: 100%;
  height: auto;
  max-height: 360px;
  display: block;
}
.reel-meta { padding-top: 8px; }
.reel-meta-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 6px;
  margin-bottom: 4px;
}
.badge-loop {
  font-size: 0.78rem;
  font-weight: 700;
  color: var(--cedar);
}
.reel-cap {
  margin: 0;
  font-size: 0.88rem;
  line-height: 1.48;
  color: var(--ink);
}

/* ==========================================================================
   End-of-Chapter Tactile Expandable Photo Pouch
   ========================================================================== */
.photo-pouch {
  margin-top: 26px;
}
.pouch-toggle {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 13px 18px;
  border-radius: 14px;
  border: 1.5px dashed var(--paper-edge);
  background: var(--pouch-bg);
  color: var(--ink);
  font-family: var(--font-sans);
  font-size: 0.92rem;
  font-weight: 700;
  cursor: pointer;
  transition: border-color 0.2s ease, background-color 0.2s ease, transform 0.2s ease;
}
.pouch-toggle:hover {
  border-color: var(--brand);
  transform: translateY(-1px);
}
.pouch-count {
  padding: 2px 10px;
  border-radius: 999px;
  background: var(--brand);
  color: #f8f9f4;
  font-family: var(--font-mono);
  font-size: 0.78rem;
}
html[data-theme="dark"] .pouch-count { color: #102018; }
.pouch-chevron { transition: transform 0.24s ease; }
.pouch-toggle[aria-expanded="true"] .pouch-chevron { transform: rotate(180deg); }
.pouch-drawer {
  margin-top: 18px;
  padding: 18px;
  border-radius: 16px;
  background: var(--bg-alt);
  border: 1px solid var(--paper-edge);
}

/* ==========================================================================
   《尋光護照》 6-Stamp Vintage Forest Collector
   ========================================================================== */
.passport-section {
  position: relative;
  z-index: 2;
  max-width: 1040px;
  margin: 42px auto 34px;
  padding: 0 16px;
  scroll-margin-top: 70px;
}
.passport-booklet {
  position: relative;
  padding: 28px 22px 24px;
  border-radius: 20px;
  background: var(--note-bg);
  border: 1px solid var(--paper-edge);
  box-shadow: var(--shadow-3d);
}
.passport-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 14px;
  margin-bottom: 18px;
}
.passport-kicker {
  font-family: var(--font-mono);
  font-size: 0.76rem;
  color: var(--cedar);
  letter-spacing: 0.06em;
}
.passport-title {
  margin: 4px 0 4px;
  font-family: var(--font-serif);
  font-size: 1.42rem;
}
.passport-desc {
  margin: 0;
  font-size: 0.88rem;
  color: var(--ink-soft);
}
.passport-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}
.passport-counter {
  font-family: var(--font-mono);
  font-size: 0.86rem;
  font-weight: 700;
  color: var(--brand);
}
.stamp-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 12px;
}
.stamp-slot {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  padding: 12px 8px;
  border-radius: 14px;
  border: 1px dashed var(--paper-edge);
  background: var(--paper);
  text-decoration: none;
  color: var(--ink-soft);
  transition: transform 0.2s ease, border-color 0.2s ease;
}
.stamp-slot:hover { transform: translateY(-2px); border-color: var(--brand); }
.stamp-ring {
  width: 112px;
  height: 112px;
  border-radius: 50%;
  border: 2px dashed var(--paper-edge);
  background: var(--bg);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  padding: 8px;
  transform: rotate(-7deg);
  transition: all 0.35s cubic-bezier(0.22, 1, 0.36, 1);
}
.stamp-slot.is-stamped {
  border-style: solid;
  border-color: rgba(29, 71, 52, 0.35);
  color: var(--ink);
}
.stamp-slot.is-stamped .stamp-ring {
  border: 2.5px solid var(--brand);
  background: radial-gradient(circle, rgba(223, 163, 40, 0.14), rgba(29, 71, 52, 0.08));
  box-shadow: inset 0 0 0 3px var(--paper), inset 0 0 0 4px var(--brand);
  transform: rotate(-5deg) scale(1.03);
}
.stamp-icon-wrap {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  color: var(--ink-soft);
  opacity: 0.45;
  transition: color 0.3s ease, opacity 0.3s ease, transform 0.3s ease;
}
.stamp-svg {
  width: 26px;
  height: 26px;
  display: block;
}
.stamp-slot.is-stamped .stamp-icon-wrap {
  color: var(--brand);
  opacity: 1;
  transform: scale(1.06);
}
html[data-theme="dark"] .stamp-slot.is-stamped .stamp-icon-wrap {
  color: #f0be52;
}
.stamp-ch { font-family: var(--font-mono); font-size: 0.75rem; font-weight: 700; color: var(--cedar); line-height: 1.1; }
.stamp-word { font-size: 0.78rem; font-weight: 700; text-align: center; line-height: 1.2; max-width: 88px; color: var(--ink-soft); }
.stamp-slot.is-stamped .stamp-word { color: var(--ink); }
.stamp-state { font-size: 0.78rem; font-weight: 600; }

.stamp-toast {
  position: fixed;
  right: 16px;
  bottom: 18px;
  z-index: 60;
  padding: 10px 16px;
  border-radius: 999px;
  background: #132030;
  color: #f8e3a8;
  border: 1px solid rgba(240, 190, 82, 0.5);
  font-size: 0.85rem;
  font-weight: 600;
  box-shadow: 0 10px 26px rgba(0, 0, 0, 0.34);
}

/* ==========================================================================
   Footer & Lightbox
   ========================================================================== */
.site-footer {
  position: relative;
  z-index: 2;
  padding: 28px 16px 46px;
  text-align: center;
  border-top: 1px solid var(--paper-edge);
}
.footer-title {
  margin: 0;
  font-family: var(--font-serif);
  font-weight: 700;
  font-size: 1.05rem;
}
.footer-meta {
  margin: 6px 0 14px;
  font-size: 0.88rem;
  color: var(--ink-soft);
}
.back-top {
  display: inline-block;
  padding: 7px 16px;
  border-radius: 999px;
  border: 1px solid var(--paper-edge);
  color: var(--ink);
  text-decoration: none;
  font-size: 0.84rem;
  font-weight: 600;
}

.lightbox {
  position: fixed;
  inset: 0;
  z-index: 120;
  display: flex;
  align-items: center;
  justify-content: center;
}
.lightbox[hidden] { display: none; }
.lb-backdrop {
  position: absolute;
  inset: 0;
  background: rgba(10, 17, 14, 0.92);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
}
.lb-shell {
  position: relative;
  z-index: 2;
  width: 100%;
  height: 100dvh;
  max-height: 100vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  color: #f7f4ea;
  padding: 12px 14px;
}
.lb-topbar {
  flex: 0 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
}
.lb-counter {
  font-family: var(--font-mono);
  font-size: 0.86rem;
  color: #f0be52;
}
.lb-actions { display: flex; gap: 8px; }
.lb-btn {
  padding: 6px 13px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.25);
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
}
.lb-stage {
  position: relative;
  flex: 1 1 auto;
  min-height: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 10px 0;
  overflow: hidden;
}
.lb-img-wrap {
  max-width: 100%;
  max-height: 100%;
  overflow: auto;
  display: flex;
  align-items: center;
  justify-content: center;
}
#lbImg {
  max-width: min(92vw, 1180px);
  max-height: 76vh;
  width: auto;
  height: auto;
  border-radius: 8px;
  transition: transform 0.25s ease;
}
.lightbox.is-zoomed .lb-img-wrap {
  display: block;
  width: 100%;
  height: 100%;
  padding: 12px;
  text-align: center;
}
.lightbox.is-zoomed #lbImg {
  display: block;
  margin: 0 auto;
  max-width: none;
  max-height: none;
  width: min(160vw, 1500px);
  height: auto;
  cursor: zoom-out;
}
.lb-arrow {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  width: 44px;
  height: 44px;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.26);
  background: rgba(15, 24, 20, 0.72);
  color: #fff;
  font-size: 1.6rem;
  cursor: pointer;
  z-index: 3;
}
.lb-prev { left: 6px; }
.lb-next { right: 6px; }
.lb-caption-bar {
  flex: 0 0 auto;
  text-align: center;
  max-width: 720px;
  margin: 0 auto;
}
.lb-meta {
  font-family: var(--font-mono);
  font-size: 0.78rem;
  color: #f0be52;
}
.lb-cap {
  margin: 3px 0 0;
  font-size: 0.94rem;
  color: #f7f4ea;
}

/* ==========================================================================
   No.32 (P137) Couple Selfie Warm-Gold Keepsake Accent
   ========================================================================== */
.polaroid-couple {
  background: linear-gradient(160deg, #fffef9 0%, #fcf4e1 100%);
  border: 1.5px solid rgba(199, 139, 20, 0.44);
  box-shadow:
    0 3px 8px rgba(126, 83, 51, 0.12),
    0 18px 34px -12px rgba(199, 139, 20, 0.24),
    inset 0 0 0 4px rgba(255, 250, 236, 0.85),
    inset 0 0 0 5px rgba(199, 139, 20, 0.18);
  transition: transform 0.28s ease, box-shadow 0.35s ease, border-color 0.35s ease;
}
.polaroid-couple.is-cherished {
  border-color: rgba(199, 139, 20, 0.82);
  box-shadow:
    0 4px 14px rgba(199, 139, 20, 0.24),
    0 20px 38px -10px rgba(240, 190, 82, 0.38),
    inset 0 0 0 4px rgba(255, 250, 236, 0.92),
    inset 0 0 0 5.5px rgba(199, 139, 20, 0.42);
}
html[data-theme="dark"] .polaroid-couple {
  background: linear-gradient(160deg, #272e28 0%, #202520 100%);
  border-color: rgba(240, 190, 82, 0.45);
  box-shadow:
    0 4px 12px rgba(0, 0, 0, 0.42),
    0 18px 34px -12px rgba(240, 190, 82, 0.22),
    inset 0 0 0 4px rgba(34, 42, 37, 0.85),
    inset 0 0 0 5px rgba(240, 190, 82, 0.22);
}
html[data-theme="dark"] .polaroid-couple.is-cherished {
  border-color: rgba(245, 204, 112, 0.85);
  box-shadow:
    0 6px 18px rgba(0, 0, 0, 0.48),
    0 20px 38px -10px rgba(240, 190, 82, 0.35),
    inset 0 0 0 4px rgba(34, 42, 37, 0.9),
    inset 0 0 0 5.5px rgba(245, 204, 112, 0.48);
}
.couple-ribbon {
  position: absolute;
  top: 14px;
  right: 16px;
  z-index: 4;
  padding: 3px 10px;
  border-radius: 999px;
  background: linear-gradient(135deg, #fff8e2 0%, #f5df9f 100%);
  border: 1px solid rgba(154, 102, 16, 0.42);
  color: #5d3a08;
  font-size: 0.76rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  box-shadow: 0 3px 10px rgba(92, 58, 8, 0.22);
  pointer-events: none;
}
html[data-theme="dark"] .couple-ribbon {
  background: linear-gradient(135deg, #3c321d 0%, #2a2214 100%);
  border-color: rgba(240, 190, 82, 0.55);
  color: #f8dfa0;
}
.couple-actions {
  margin-top: 10px;
  display: flex;
  align-items: center;
  justify-content: flex-start;
}
.couple-keepsake-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  border-radius: 999px;
  border: 1px solid rgba(154, 102, 16, 0.42);
  background: linear-gradient(180deg, #fffdf4 0%, #f6e7be 100%);
  color: #5c3a0a;
  font-family: var(--font-sans);
  font-size: 0.82rem;
  font-weight: 700;
  cursor: pointer;
  box-shadow: 0 2px 6px rgba(126, 83, 51, 0.14), inset 0 1px 0 rgba(255, 255, 255, 0.9);
  transition: transform 0.18s ease, box-shadow 0.22s ease, background 0.22s ease, color 0.22s ease;
}
.couple-keepsake-btn:hover {
  transform: translateY(-1px);
  border-color: #b47710;
  box-shadow: 0 4px 12px rgba(199, 139, 20, 0.24);
}
.couple-keepsake-btn.is-active {
  background: linear-gradient(180deg, #c78b14 0%, #9b670b 100%);
  color: #fffdf8;
  border-color: #8f5f0a;
  box-shadow: 0 4px 14px rgba(155, 103, 11, 0.34), inset 0 1px 0 rgba(255, 240, 195, 0.45);
}
html[data-theme="dark"] .couple-keepsake-btn {
  background: linear-gradient(180deg, #352e20 0%, #262016 100%);
  border-color: rgba(240, 190, 82, 0.45);
  color: #f6df9f;
}
html[data-theme="dark"] .couple-keepsake-btn.is-active {
  background: linear-gradient(180deg, #f0be52 0%, #cf9522 100%);
  color: #161d17;
  border-color: #f5d178;
}
.couple-heart-ic { font-size: 0.95rem; line-height: 1; }
.couple-sparkle-layer {
  position: absolute;
  inset: 0;
  overflow: hidden;
  border-radius: inherit;
  pointer-events: none;
  z-index: 5;
}
.couple-particle {
  position: absolute;
  bottom: 24%;
  font-size: 1rem;
  color: #d99716;
  text-shadow: 0 2px 8px rgba(240, 190, 82, 0.55);
  opacity: 0;
  animation: coupleFloat 1.5s ease-out forwards;
}
@keyframes coupleFloat {
  0% { opacity: 0; transform: translate3d(0, 8px, 0) scale(0.65); }
  20% { opacity: 0.95; }
  100% { opacity: 0; transform: translate3d(var(--dx, 0px), -110px, 0) scale(1.18); }
}

/* ==========================================================================
   Responsive Breakpoints (Mobile Portrait, Mobile Landscape, Tablet, Desktop)
   ========================================================================== */
@media (max-width: 860px) {
  .grid-3 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .feature-split,
  .frog-showcase,
  .audio-reel-split,
  .grid-finale { grid-template-columns: 1fr; }
  .stamp-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 760px) {
  .map-stop-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 600px) {
  .grid-2, .grid-3, .video-grid-2 { grid-template-columns: 1fr; }
  .brand-text { display: none; }
  .nav-pill { min-height: 40px; padding: 7px 13px; }
  .passport-mini { min-height: 40px; padding: 6px 10px; }
  .font-toggle { min-width: 40px; min-height: 40px; height: 40px; }
  .theme-toggle { width: 40px; height: 40px; }
  .craft-btn { min-height: 40px; min-width: 40px; padding: 8px 14px; }
  .craft-btn-sm { min-height: 40px; min-width: 40px; padding: 7px 13px; }
  .mini-lb-btn { min-height: 40px; min-width: 44px; padding: 6px 8px; display: inline-flex; align-items: center; justify-content: center; }
  .sub-toggle-btn { min-height: 40px; min-width: 40px; padding: 7px 13px; }
  .cue-chip { min-height: 40px; min-width: 40px; padding: 7px 12px; }
  .couple-keepsake-btn { min-height: 40px; min-width: 44px; padding: 8px 15px; }
  .hero { min-height: 76vh; }
  .hero-content { padding: 38px 16px 30px; }
  .map-paper { padding: 20px 14px 16px; }
  .map-stop-grid { grid-template-columns: 1fr; gap: 8px; }
  .chapter { padding: 40px 14px 36px; }
  .stamp-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .reel-card { flex: 0 0 210px; }
  .cinema-sub-layer { bottom: 72px; }
  .cinema-sub-pill { padding: 6px 14px 8px; font-size: 0.86rem; }
}
@media (max-width: 480px) {
  .title-sep { display: none; }
  .hero-title { display: flex; flex-direction: column; gap: 2px; }
  .map-pin-title, .map-pin-time { display: none; }
}
@media (max-height: 460px) {
  .header-inner { padding: 6px 14px; }
  .hero { min-height: calc(100svh - 52px); }
  .hero-content { padding: 8px 20px 12px; }
  .hero-kicker { padding: 3px 10px; font-size: 0.76rem; }
  .hero-title { margin: 4px 0; font-size: clamp(1.38rem, 3.2vw, 1.92rem); line-height: 1.2; }
  .hero-sub { font-size: 0.84rem; line-height: 1.45; }
  .hero-stats { margin-top: 8px; gap: 6px; }
  .hero-stats span { padding: 3px 10px; font-size: 0.76rem; }
  .hero-cta { margin-top: 9px; padding: 7px 18px; font-size: 0.84rem; }
}

/* Respect prefers-reduced-motion */
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  *, *::before, *::after { transition-duration: 0.01ms !important; animation-duration: 0.01ms !important; }
  .lantern-canvas, .couple-sparkle-layer { display: none; }
}
"""


APP_JS = r"""(() => {
  'use strict';

  const htmlEl = document.documentElement;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Non-render-blocking Google Fonts activation: let Hero cover image finish first on 4G, then swap fonts smoothly
  const gfontSheet = document.getElementById('gfontSheet');
  if (gfontSheet) {
    const activateFonts = () => { if (gfontSheet.media !== 'all') gfontSheet.media = 'all'; };
    const heroImg = document.querySelector('.hero-media img');
    if (!heroImg || heroImg.complete) {
      activateFonts();
    } else {
      heroImg.addEventListener('load', activateFonts, { once: true });
      heroImg.addEventListener('error', activateFonts, { once: true });
      setTimeout(activateFonts, 1400);
    }
  }

  /* ------------------------------------------------------------------
     1. Theme Toggle (Default: Light Mode; User Choice Saved)
  ------------------------------------------------------------------ */
  const THEME_KEY = 'mabu-theme';
  const themeBtn = document.getElementById('themeToggle');
  const themeIcon = document.getElementById('themeIcon');

  function applyTheme(theme) {
    const t = theme === 'dark' ? 'dark' : 'light';
    htmlEl.dataset.theme = t;
    if (themeIcon) themeIcon.textContent = t === 'dark' ? '☀' : '☾';
    try { localStorage.setItem(THEME_KEY, t); } catch (_) {}
  }

  let savedTheme = 'light';
  try {
    savedTheme = localStorage.getItem(THEME_KEY) === 'dark' ? 'dark' : 'light';
  } catch (_) {}
  applyTheme(savedTheme);

  if (themeBtn) {
    themeBtn.addEventListener('click', () => {
      applyTheme(htmlEl.dataset.theme === 'dark' ? 'light' : 'dark');
    });
  }

  /* ------------------------------------------------------------------
     1b. Elder-Friendly Font Scale Toggle (Standard <-> Large, A+)
  ------------------------------------------------------------------ */
  const FONT_KEY = 'mabu-font-scale';
  const fontBtn = document.getElementById('fontSizeToggle');
  const fontLabel = document.getElementById('fontToggleLabel');

  function applyFontScale(scale) {
    const isLarge = scale === 'large';
    htmlEl.dataset.fontScale = isLarge ? 'large' : 'normal';
    if (fontBtn) {
      fontBtn.classList.toggle('is-active', isLarge);
      fontBtn.setAttribute('aria-pressed', isLarge ? 'true' : 'false');
      fontBtn.setAttribute('title', isLarge ? '目前為大字模式，點擊還原標準字級' : '切換大字閱讀模式（標準／放大）');
    }
    if (fontLabel) fontLabel.textContent = isLarge ? 'A-' : 'A+';
    try { localStorage.setItem(FONT_KEY, isLarge ? 'large' : 'normal'); } catch (_) {}
  }

  let savedFontScale = 'normal';
  try {
    savedFontScale = localStorage.getItem(FONT_KEY) === 'large' ? 'large' : 'normal';
  } catch (_) {}
  applyFontScale(savedFontScale);

  if (fontBtn) {
    fontBtn.addEventListener('click', () => {
      applyFontScale(htmlEl.dataset.fontScale === 'large' ? 'normal' : 'large');
    });
  }

  /* ------------------------------------------------------------------
     2. Read Progress, Capsule Nav Scroll-Spy & 6-Hour Sky Progression
  ------------------------------------------------------------------ */
  const progressBar = document.getElementById('readProgressBar');
  const navPills = Array.from(document.querySelectorAll('.nav-pill[data-nav]'));
  const observedSections = Array.from(document.querySelectorAll('#footprint-map, section.chapter, #passport'));

  function setActiveNav(id) {
    navPills.forEach(a => {
      const on = a.dataset.nav === id;
      a.classList.toggle('is-active', on);
      if (on) a.scrollIntoView({ behavior: 'auto', block: 'nearest', inline: 'center' });
    });
  }

  window.addEventListener('scroll', () => {
    const docH = document.documentElement.scrollHeight - window.innerHeight;
    const pct = docH > 0 ? Math.min(100, Math.max(0, (window.scrollY / docH) * 100)) : 0;
    if (progressBar) progressBar.style.width = pct.toFixed(1) + '%';
    if (docH > 0 && window.scrollY >= docH - 140) {
      htmlEl.dataset.sky = 'day';
      setActiveNav('passport');
    }
  }, { passive: true });

  // Lazy video poster & portrait blurred backdrop hydration (cuts 4G startup contention while preventing black frames)
  function hydrateVideoPoster(vid) {
    if (!vid) return;
    const p = vid.getAttribute('data-poster');
    if (p && !vid.getAttribute('poster')) {
      vid.setAttribute('poster', p);
    }
    const stage = vid.closest('.video-stage-port[data-poster-bg]');
    if (stage && !stage.style.getPropertyValue('--poster-bg')) {
      const bg = stage.getAttribute('data-poster-bg');
      if (bg) stage.style.setProperty('--poster-bg', `url('${bg}')`);
    }
  }
  const lazyVideos = Array.from(document.querySelectorAll('video[data-poster]'));
  if ('IntersectionObserver' in window && lazyVideos.length) {
    const posterIO = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (!e.isIntersecting) return;
        hydrateVideoPoster(e.target);
        posterIO.unobserve(e.target);
      });
    }, { rootMargin: '650px 0px', threshold: 0.01 });
    lazyVideos.forEach(v => {
      posterIO.observe(v);
      v.addEventListener('pointerenter', () => hydrateVideoPoster(v), { once: true });
      v.addEventListener('touchstart', () => hydrateVideoPoster(v), { once: true, passive: true });
      v.addEventListener('play', () => hydrateVideoPoster(v), { once: true });
    });
  } else {
    lazyVideos.forEach(hydrateVideoPoster);
  }

  /* ------------------------------------------------------------------
     2b. No.32 (P137) Couple Selfie Keepsake Sparkle Interaction
  ------------------------------------------------------------------ */
  const COUPLE_KEY = 'mabu-couple-keepsake-v1';
  const coupleCard = document.querySelector('.polaroid-couple');
  const coupleBtn = document.getElementById('coupleKeepsakeBtn');
  const coupleTxt = document.getElementById('coupleKeepsakeText');
  const coupleSparkles = document.getElementById('coupleSparkleLayer');

  function burstCoupleSparkles() {
    if (!coupleSparkles || reducedMotion) return;
    const glyphs = ['✦', '♡', '✧', '💛', '✦', '♡'];
    glyphs.forEach((g, i) => {
      const sp = document.createElement('span');
      sp.className = 'couple-particle';
      sp.textContent = g;
      sp.style.left = (16 + i * 13 + (i % 2) * 4) + '%';
      sp.style.setProperty('--dx', ((i % 2 === 0 ? -1 : 1) * (12 + i * 4)) + 'px');
      sp.style.animationDelay = (i * 0.08) + 's';
      coupleSparkles.appendChild(sp);
      setTimeout(() => sp.remove(), 1700);
    });
  }

  function applyCoupleState(saved, animate) {
    if (coupleCard) coupleCard.classList.toggle('is-cherished', saved);
    if (coupleBtn) {
      coupleBtn.classList.toggle('is-active', saved);
      coupleBtn.setAttribute('aria-pressed', saved ? 'true' : 'false');
      const ic = coupleBtn.querySelector('.couple-heart-ic');
      if (ic) ic.textContent = saved ? '♥' : '♡';
    }
    if (coupleTxt) coupleTxt.textContent = saved ? '已珍藏這張兩人合照' : '珍藏兩人時刻';
    if (saved && animate) burstCoupleSparkles();
    try { localStorage.setItem(COUPLE_KEY, saved ? '1' : '0'); } catch (_) {}
  }

  if (coupleBtn) {
    let initSaved = false;
    try { initSaved = localStorage.getItem(COUPLE_KEY) === '1'; } catch (_) {}
    applyCoupleState(initSaved, false);
    coupleBtn.addEventListener('click', e => {
      e.stopPropagation();
      const next = coupleBtn.getAttribute('aria-pressed') !== 'true';
      applyCoupleState(next, next);
    });
  }

  /* ------------------------------------------------------------------
     3. 《尋光護照》 6-Stamp Vintage Collector
  ------------------------------------------------------------------ */
  const STAMP_KEY = 'mabu-passport-stamps-v1';
  const chapterEls = Array.from(document.querySelectorAll('section.chapter'));
  const miniCount = document.getElementById('passportMiniCount');
  const fullCount = document.getElementById('passportCounter');
  const stampToast = document.getElementById('stampToast');
  let toastTimer = null;

  let collected = new Set();
  try {
    const raw = JSON.parse(localStorage.getItem(STAMP_KEY) || '[]');
    if (Array.isArray(raw)) raw.forEach(id => collected.add(id));
  } catch (_) {}

  function renderPassport() {
    chapterEls.forEach(ch => {
      const cid = ch.dataset.chapter;
      const slot = document.querySelector(`[data-stamp-slot="${cid}"]`);
      const done = collected.has(cid);
      if (slot) {
        slot.classList.toggle('is-stamped', done);
        const st = slot.querySelector('.stamp-state');
        if (st) st.textContent = done ? '已蓋章 ✓' : '尚未集章';
      }
    });
    const n = collected.size;
    if (miniCount) miniCount.textContent = `${n}/6`;
    if (fullCount) fullCount.textContent = n === 6 ? '🎉 已收集 6 / 6 枚（尋光完成！）' : `已收集 ${n} / 6 枚`;
  }

  function showStampToast(msg) {
    if (!stampToast) return;
    stampToast.textContent = msg;
    stampToast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { stampToast.hidden = true; }, 2600);
  }

  function earnStamp(chEl, silent) {
    const cid = chEl.dataset.chapter;
    if (!cid || collected.has(cid)) return;
    collected.add(cid);
    try { localStorage.setItem(STAMP_KEY, JSON.stringify(Array.from(collected))); } catch (_) {}
    renderPassport();
    if (!silent) {
      showStampToast(`🎟️ 尋光護照蓋章：${chEl.dataset.stampIcon} ${chEl.dataset.stampName}（${collected.size}/6）`);
    }
  }

  const stampAllBtn = document.getElementById('passportStampAll');
  if (stampAllBtn) {
    stampAllBtn.addEventListener('click', () => {
      chapterEls.forEach(ch => earnStamp(ch, true));
      showStampToast('🎉 六枚《尋光護照》森林印章已全部蓋滿！');
    });
  }
  renderPassport();

  if ('IntersectionObserver' in window) {
    const spyIO = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (!e.isIntersecting) return;
        const id = e.target.id;
        setActiveNav(id);
        if (e.target.dataset.sky) {
          htmlEl.dataset.sky = e.target.dataset.sky;
        } else if (id === 'footprint-map') {
          htmlEl.dataset.sky = 'day';
        }
        if (e.target.classList.contains('chapter')) {
          earnStamp(e.target, false);
        }
      });
    }, { rootMargin: '-28% 0px -52% 0px', threshold: 0.01 });
    observedSections.forEach(s => spyIO.observe(s));
  }

  /* ------------------------------------------------------------------
     4. Expandable Per-Chapter Photo Pouches
  ------------------------------------------------------------------ */
  document.querySelectorAll('.pouch-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
      const targetId = btn.getAttribute('aria-controls');
      const drawer = targetId ? document.getElementById(targetId) : null;
      if (!drawer) return;
      const opening = btn.getAttribute('aria-expanded') !== 'true';
      btn.setAttribute('aria-expanded', opening ? 'true' : 'false');
      drawer.hidden = !opening;
    });
  });

  /* ------------------------------------------------------------------
     5. Interactive Feature A: 美美《Bad》抖胸 2-Frame Flip Card (P120 <-> P121)
  ------------------------------------------------------------------ */
  const badCard = document.getElementById('badFlipCard');
  const badTap = document.getElementById('badTapZone');
  const badFlipBtn = document.getElementById('badFlipBtn');
  const badDanceBtn = document.getElementById('badDanceBtn');
  const badFramePill = document.getElementById('badFramePill');
  const badCapText = document.getElementById('badCapText');
  const badTime = badCard?.dataset.time || '12:50';
  const badMeta = [
    { pill: `第 1 格 · ${badTime}`, cap: '吃飽精神來了，美美突然在野餐墊上跳起《Bad》的抖胸。' },
    { pill: `第 2 格 · ${badTime}`, cap: '這張也是《Bad》抖胸連拍，瞇眼表情超好笑。' },
  ];
  let badFrame = 0;
  let badTimer = null;

  function setBadFrame(f) {
    badFrame = f % 2;
    if (badCard) badCard.dataset.frame = String(badFrame);
    if (badFramePill) badFramePill.textContent = badMeta[badFrame].pill;
    if (badCapText) badCapText.textContent = badMeta[badFrame].cap;
    if (badFlipBtn) badFlipBtn.textContent = `👆 切換動作（${badFrame + 1} / 2）`;
  }
  function stopBadDance() {
    if (badTimer) { clearInterval(badTimer); badTimer = null; }
    if (badDanceBtn) {
      badDanceBtn.setAttribute('aria-pressed', 'false');
      badDanceBtn.textContent = '💃 連拍抖胸';
    }
  }
  if (badTap) {
    badTap.addEventListener('click', () => { stopBadDance(); setBadFrame(badFrame + 1); });
    badTap.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); stopBadDance(); setBadFrame(badFrame + 1); }
    });
  }
  if (badFlipBtn) badFlipBtn.addEventListener('click', () => { stopBadDance(); setBadFrame(badFrame + 1); });
  if (badDanceBtn) {
    badDanceBtn.addEventListener('click', () => {
      if (badTimer) {
        stopBadDance();
      } else {
        badDanceBtn.setAttribute('aria-pressed', 'true');
        badDanceBtn.textContent = '⏸ 暫停抖胸';
        setBadFrame(badFrame + 1);
        badTimer = setInterval(() => setBadFrame(badFrame + 1), 380);
      }
    });
  }

  /* ------------------------------------------------------------------
     6. Interactive Feature B: 愛心沙坑全景 ⇄ 貫通隧道 Compare Slider
  ------------------------------------------------------------------ */
  const sandCompare = document.getElementById('sandCompare');
  const sandRange = document.getElementById('sandRange');
  const sandBtns = Array.from(document.querySelectorAll('[data-compare-set]'));
  function setSandSplit(val) {
    const v = Math.min(96, Math.max(4, Number(val)));
    if (sandCompare) sandCompare.style.setProperty('--split', v + '%');
    if (sandRange) sandRange.value = String(v);
    if (sandBtns.length) {
      let bestBtn = null;
      let bestDiff = Infinity;
      sandBtns.forEach(b => {
        const d = Math.abs(Number(b.dataset.compareSet) - v);
        if (d < bestDiff) { bestDiff = d; bestBtn = b; }
      });
      sandBtns.forEach(b => {
        const active = b === bestBtn && bestDiff <= 15;
        b.classList.toggle('craft-btn-primary', active);
        b.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
    }
  }
  if (sandRange) {
    sandRange.addEventListener('input', () => setSandSplit(sandRange.value));
  }
  sandBtns.forEach(b => {
    b.addEventListener('click', () => setSandSplit(b.dataset.compareSet));
  });
  setSandSplit(52);

  /* ------------------------------------------------------------------
     7. Interactive Feature C: 枯草找青蛙 True 2.2x Spotlight Magnifier (P274)
  ------------------------------------------------------------------ */
  const frogStage = document.getElementById('frogStage');
  const frogLens = document.getElementById('frogLens');
  const frogHintBtn = document.getElementById('frogHintBtn');
  const FROG_ZOOM = 2.2;

  function moveFrogLens(pctX, pctY) {
    if (!frogStage || !frogLens) return;
    const x = Math.min(96, Math.max(4, pctX));
    const y = Math.min(96, Math.max(4, pctY));
    const sw = frogStage.clientWidth || 560;
    const sh = frogStage.clientHeight || 380;
    const lw = frogLens.offsetWidth || 126;
    const lh = frogLens.offsetHeight || 126;
    const bgW = sw * FROG_ZOOM;
    const bgH = sh * FROG_ZOOM;
    const bgX = -((x / 100) * bgW - lw / 2);
    const bgY = -((y / 100) * bgH - lh / 2);
    frogLens.style.left = x + '%';
    frogLens.style.top = y + '%';
    frogLens.style.backgroundSize = `${bgW.toFixed(1)}px ${bgH.toFixed(1)}px`;
    frogLens.style.backgroundPosition = `${bgX.toFixed(1)}px ${bgY.toFixed(1)}px`;
    frogStage.dataset.active = 'true';
  }
  if (frogStage) {
    frogStage.addEventListener('pointermove', e => {
      const r = frogStage.getBoundingClientRect();
      moveFrogLens(((e.clientX - r.left) / r.width) * 100, ((e.clientY - r.top) / r.height) * 100);
    });
    frogStage.addEventListener('pointerleave', () => {
      if (!frogStage.classList.contains('show-hint')) frogStage.dataset.active = 'false';
    });
    frogStage.addEventListener('click', e => {
      const r = frogStage.getBoundingClientRect();
      moveFrogLens(((e.clientX - r.left) / r.width) * 100, ((e.clientY - r.top) / r.height) * 100);
    });
    window.addEventListener('resize', () => {
      if (frogStage.classList.contains('show-hint')) {
        moveFrogLens(Number(frogStage.dataset.fx || 47), Number(frogStage.dataset.fy || 58));
      }
    }, { passive: true });
  }
  if (frogHintBtn && frogStage) {
    frogHintBtn.addEventListener('click', () => {
      const on = !frogStage.classList.contains('show-hint');
      frogStage.classList.toggle('show-hint', on);
      frogHintBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
      frogHintBtn.textContent = on ? '🐸 已聚焦小青蛙' : '🔍 聚焦小青蛙';
      if (on) {
        moveFrogLens(Number(frogStage.dataset.fx || 47), Number(frogStage.dataset.fy || 58));
      } else {
        frogStage.dataset.active = 'false';
      }
    });
  }

  /* ------------------------------------------------------------------
     8. V17 Cinema Glass Subtitles + Progress Bar + Clickable Transcript
  ------------------------------------------------------------------ */
  const v17Video = document.getElementById('v17Video');
  const v17Layer = document.getElementById('v17CinemaLayer');
  const v17Pill = document.getElementById('v17CinemaPill');
  const v17Text = document.getElementById('v17CinemaText');
  const v17Progress = document.getElementById('v17SubProgress');
  const v17Toggle = document.getElementById('v17SubToggle');
  const cueChips = Array.from(document.querySelectorAll('#v17Transcript .cue-chip'));
  let v17Cues = [];
  try { v17Cues = JSON.parse(document.getElementById('v17-cues-data')?.textContent || '[]'); } catch (_) {}

  let subEnabled = true;
  let lastCueIdx = -2;

  function syncNativeTrackMode() {
    if (!v17Video || !v17Video.textTracks || !v17Video.textTracks.length) return;
    const isFS = document.fullscreenElement === v17Video;
    // Inline: hide native track so our Cinema Glass Pill renders cleanly without duplicate captions
    // Fullscreen: hand back to native track if subtitles are enabled
    v17Video.textTracks[0].mode = (isFS && subEnabled) ? 'showing' : 'hidden';
  }

  function pulseSubtitlePill() {
    if (!v17Pill || reducedMotion) return;
    v17Pill.classList.remove('is-cue-pulse');
    void v17Pill.offsetWidth;
    v17Pill.classList.add('is-cue-pulse');
  }

  function updateV17Subtitle() {
    if (!v17Video || !v17Pill || !v17Text) return;
    const t = v17Video.currentTime || 0;
    const idx = v17Cues.findIndex(c => t >= c.start && t <= c.end);
    cueChips.forEach((chip, i) => chip.classList.toggle('is-current', i === idx));
    if (idx !== -1) {
      const cue = v17Cues[idx];
      v17Pill.dataset.empty = 'false';
      v17Text.textContent = cue.text;
      if (idx !== lastCueIdx) { lastCueIdx = idx; pulseSubtitlePill(); }
      if (v17Progress) {
        const span = Math.max(0.1, cue.end - cue.start);
        const pct = Math.min(100, Math.max(0, ((t - cue.start) / span) * 100));
        v17Progress.style.width = pct.toFixed(1) + '%';
      }
    } else if (v17Video.paused && t < 0.2) {
      lastCueIdx = -1;
      v17Pill.dataset.empty = 'true';
      v17Text.textContent = '點擊播放・同步顯示現場對話字幕';
      if (v17Progress) v17Progress.style.width = '0%';
    } else {
      lastCueIdx = -1;
      v17Pill.dataset.empty = 'true';
      v17Text.textContent = '（荷花池畔現場收音）';
      if (v17Progress) v17Progress.style.width = '0%';
    }
  }

  let pendingSeek = null;

  if (v17Video) {
    v17Video.addEventListener('loadedmetadata', () => {
      syncNativeTrackMode();
      if (pendingSeek !== null) {
        v17Video.currentTime = pendingSeek;
        pendingSeek = null;
      }
    });
    v17Video.addEventListener('play', syncNativeTrackMode);
    v17Video.addEventListener('timeupdate', updateV17Subtitle);
    document.addEventListener('fullscreenchange', syncNativeTrackMode);
  }
  if (v17Toggle && v17Layer) {
    v17Toggle.addEventListener('click', () => {
      subEnabled = !subEnabled;
      v17Toggle.setAttribute('aria-pressed', subEnabled ? 'true' : 'false');
      v17Toggle.textContent = subEnabled ? '字幕：開' : '字幕：關';
      v17Layer.classList.toggle('is-hidden', !subEnabled);
      syncNativeTrackMode();
    });
  }
  cueChips.forEach((chip, idx) => {
    chip.addEventListener('click', () => {
      if (!v17Video) return;
      const target = Number(chip.dataset.seek || 0) + 0.05;
      cueChips.forEach((c, i) => c.classList.toggle('is-current', i === idx));
      if (v17Pill && v17Text && v17Cues[idx]) {
        v17Pill.dataset.empty = 'false';
        v17Text.textContent = v17Cues[idx].text;
        lastCueIdx = idx;
        pulseSubtitlePill();
        if (v17Progress) v17Progress.style.width = '12%';
      }
      if (v17Video.readyState >= 1) {
        v17Video.currentTime = target;
      } else {
        pendingSeek = target;
      }
      v17Video.play().catch(() => {});
    });
  });

  /* ------------------------------------------------------------------
     8b. Progressive-Enhancement Scroll Reveal (Respects Reduced Motion)
  ------------------------------------------------------------------ */
  const revealCards = Array.from(document.querySelectorAll('.reveal-card'));
  if (!reducedMotion && 'IntersectionObserver' in window && revealCards.length) {
    htmlEl.classList.add('has-reveal');
    const revIO = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (!e.isIntersecting) return;
        e.target.classList.add('is-revealed');
        revIO.unobserve(e.target);
      });
    }, { rootMargin: '0px 0px -4% 0px', threshold: 0.02 });
    revealCards.forEach(el => {
      if (el.closest('.pouch-drawer')) {
        el.classList.add('is-revealed');
      } else {
        revIO.observe(el);
      }
    });
  }

  // Pause other videos when one starts playing
  const allVideos = Array.from(document.querySelectorAll('video'));
  allVideos.forEach(vid => {
    vid.addEventListener('play', () => {
      allVideos.forEach(o => { if (o !== vid && !o.paused) o.pause(); });
    });
  });

  /* ------------------------------------------------------------------
     9. Ch.6 Warm String-Light Bokeh Particles (Respects Reduced Motion)
  ------------------------------------------------------------------ */
  const lanternCanvas = document.getElementById('lanternCanvas');
  if (lanternCanvas && !reducedMotion) {
    const ctx = lanternCanvas.getContext('2d');
    const ch6 = document.getElementById('ch6');
    let W = 0, H = 0, running = false, rafId = null;
    const orbs = Array.from({ length: 24 }, (_, i) => ({
      x: (i * 0.6180339 % 1),
      y: ((i * 0.381966 + 0.1) % 1),
      r: 3 + (i % 5) * 2.2,
      vy: 0.00018 + (i % 4) * 0.00009,
      phase: i * 1.1,
    }));

    function resizeLantern() {
      if (!ch6) return;
      W = lanternCanvas.width = ch6.clientWidth;
      H = lanternCanvas.height = ch6.clientHeight;
    }
    function drawLantern(ts) {
      if (!running || !ctx) return;
      ctx.clearRect(0, 0, W, H);
      orbs.forEach(o => {
        o.y -= o.vy;
        if (o.y < -0.05) o.y = 1.05;
        const px = (o.x + Math.sin(ts * 0.0004 + o.phase) * 0.015) * W;
        const py = o.y * H;
        const alpha = 0.22 + 0.18 * Math.sin(ts * 0.0014 + o.phase);
        const grad = ctx.createRadialGradient(px, py, 0, px, py, o.r * 3.2);
        grad.addColorStop(0, `rgba(255, 224, 140, ${alpha.toFixed(2)})`);
        grad.addColorStop(0.5, `rgba(240, 190, 82, ${(alpha * 0.45).toFixed(2)})`);
        grad.addColorStop(1, 'rgba(240, 190, 82, 0)');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(px, py, o.r * 3.2, 0, Math.PI * 2);
        ctx.fill();
      });
      rafId = requestAnimationFrame(drawLantern);
    }

    resizeLantern();
    window.addEventListener('resize', resizeLantern, { passive: true });
    if ('IntersectionObserver' in window && ch6) {
      new IntersectionObserver(entries => {
        const vis = entries[0]?.isIntersecting;
        if (vis && !running) { running = true; resizeLantern(); rafId = requestAnimationFrame(drawLantern); }
        else if (!vis && running) { running = false; if (rafId) cancelAnimationFrame(rafId); }
      }, { threshold: 0.01 }).observe(ch6);
    }
  }

  /* ------------------------------------------------------------------
     10. Fullscreen Lightbox (All 81 Photos + Keyboard + Touch Swipe + Zoom)
  ------------------------------------------------------------------ */
  let LB_ITEMS = [];
  try { LB_ITEMS = JSON.parse(document.getElementById('lightbox-data')?.textContent || '[]'); } catch (_) {}

  const lb = document.getElementById('lightbox');
  const lbImg = document.getElementById('lbImg');
  const lbCounter = document.getElementById('lbCounter');
  const lbMeta = document.getElementById('lbMeta');
  const lbCap = document.getElementById('lbCap');
  const lbZoom = document.getElementById('lbZoom');
  const lbClose = document.getElementById('lbClose');
  const lbPrev = document.getElementById('lbPrev');
  const lbNext = document.getElementById('lbNext');
  const lbBackdrop = document.getElementById('lbBackdrop');
  const lbStage = document.getElementById('lbStage');
  const lbImgWrap = lbStage?.querySelector('.lb-img-wrap');

  let lbIdx = 0;

  function resetLbScroll() {
    if (lbImgWrap) {
      lbImgWrap.scrollTop = 0;
      lbImgWrap.scrollLeft = 0;
    }
  }

  function renderLb() {
    const item = LB_ITEMS[lbIdx];
    if (!item || !lbImg) return;
    lbImg.src = item.src;
    lbImg.alt = item.caption;
    lbImg.width = item.w;
    lbImg.height = item.h;
    if (lbCounter) lbCounter.textContent = `${lbIdx + 1} / ${LB_ITEMS.length}`;
    if (lbMeta) lbMeta.textContent = `${item.time} · ${item.srcLabel}`;
    if (lbCap) lbCap.textContent = item.caption;
    resetLbScroll();
  }

  function openLb(index) {
    if (!lb || !LB_ITEMS.length) return;
    lbIdx = ((index % LB_ITEMS.length) + LB_ITEMS.length) % LB_ITEMS.length;
    lb.classList.remove('is-zoomed');
    if (lbZoom) lbZoom.textContent = '放大';
    renderLb();
    window.scrollTo({ top: window.scrollY, left: 0, behavior: 'instant' });
    lb.hidden = false;
    htmlEl.style.overflow = 'hidden';
    document.body.style.overflow = 'hidden';
  }
  function closeLb() {
    if (!lb) return;
    lb.hidden = true;
    lb.classList.remove('is-zoomed');
    htmlEl.style.overflow = '';
    document.body.style.overflow = '';
  }

  document.querySelectorAll('.polaroid[data-lb-index]').forEach(el => {
    const open = () => openLb(Number(el.dataset.lbIndex));
    el.addEventListener('click', open);
    el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); } });
  });
  document.querySelectorAll('[data-open-lb]').forEach(btn => {
    btn.addEventListener('click', e => {
      e.stopPropagation();
      openLb(Number(btn.dataset.openLb));
    });
  });

  if (lbPrev) lbPrev.addEventListener('click', () => { lbIdx = (lbIdx - 1 + LB_ITEMS.length) % LB_ITEMS.length; renderLb(); });
  if (lbNext) lbNext.addEventListener('click', () => { lbIdx = (lbIdx + 1) % LB_ITEMS.length; renderLb(); });
  if (lbClose) lbClose.addEventListener('click', closeLb);
  if (lbBackdrop) lbBackdrop.addEventListener('click', closeLb);
  if (lbZoom) {
    lbZoom.addEventListener('click', () => {
      const z = lb.classList.toggle('is-zoomed');
      lbZoom.textContent = z ? '還原' : '放大';
      resetLbScroll();
    });
  }
  if (lbImg) {
    lbImg.addEventListener('click', () => {
      if (lb.classList.contains('is-zoomed')) {
        lb.classList.remove('is-zoomed');
        if (lbZoom) lbZoom.textContent = '放大';
        resetLbScroll();
      }
    });
  }

  document.addEventListener('keydown', e => {
    if (!lb || lb.hidden) return;
    if (e.key === 'Escape') closeLb();
    else if (e.key === 'ArrowLeft') { lbIdx = (lbIdx - 1 + LB_ITEMS.length) % LB_ITEMS.length; renderLb(); }
    else if (e.key === 'ArrowRight') { lbIdx = (lbIdx + 1) % LB_ITEMS.length; renderLb(); }
  });

  // Touch swipe inside lightbox
  let swipeX = null;
  if (lbStage) {
    lbStage.addEventListener('touchstart', e => { swipeX = e.touches[0].clientX; }, { passive: true });
    lbStage.addEventListener('touchend', e => {
      if (swipeX === null || lb.classList.contains('is-zoomed')) return;
      const dx = e.changedTouches[0].clientX - swipeX;
      swipeX = null;
      if (Math.abs(dx) > 48) {
        lbIdx = dx < 0 ? (lbIdx + 1) % LB_ITEMS.length : (lbIdx - 1 + LB_ITEMS.length) % LB_ITEMS.length;
        renderLb();
      }
    }, { passive: true });
  }
})();
"""


def main():
    index_html = build_html()
    index_html = re.sub(r"<(meta|link|img|source|track|input)(\b[^>]*?)\s*/>", r"<\1\2>", index_html)
    index_html = "\n".join(line.rstrip() for line in index_html.splitlines()) + "\n"
    with open(os.path.join(REPO, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_html)
    with open(os.path.join(REPO, "styles.css"), "w", encoding="utf-8") as f:
        f.write(STYLES_CSS)
    with open(os.path.join(REPO, "app.js"), "w", encoding="utf-8") as f:
        f.write(APP_JS)

    print(
        f"Built production site cleanly:\n"
        f"  index.html: {len(index_html)/1024:.1f} KB\n"
        f"  styles.css: {len(STYLES_CSS)/1024:.1f} KB\n"
        f"  app.js    : {len(APP_JS)/1024:.1f} KB\n"
        f"  photos    : {len(placed_p)} (main={sum(len(placed_p) for _ in [0]) - sum(len(c['pouch']) for c in CHAPTERS)}, pouches={sum(len(c['pouch']) for c in CHAPTERS)})\n"
        f"  videos    : {len(placed_v)} (V17 cues={len(V17_CUES)})"
    )


if __name__ == "__main__":
    main()

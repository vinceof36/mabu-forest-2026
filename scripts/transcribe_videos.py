#!/usr/bin/env python3
"""Transcribe the 9 selected audio videos using faster-whisper large-v3 (CPU int8) with confidence metrics."""

import json
import os
import subprocess
import time
from faster_whisper import WhisperModel

with open("/home/antigravity/mabu-raw/gate2/gate2_analysis.json", "r", encoding="utf-8") as f:
    data = json.load(f)
vmap = {v["vid"]: v for v in data["videos"]}

TARGET_VIDS = ["V12", "V10", "V14", "V26", "V31", "V17", "V18", "V21", "V30"]
WORK_DIR = "/home/antigravity/mabu-raw/gate2/whisper"
os.makedirs(WORK_DIR, exist_ok=True)

t0 = time.time()
print("Loading faster-whisper model: large-v3 (device=cpu, compute_type=int8)...", flush=True)
model = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
print(f"Model loaded in {time.time()-t0:.1f}s", flush=True)

PROMPT = "這是台灣一家人帶國小二年級姐姐美美和大班弟弟，到新竹北埔麻布山林逛月光山市集、挖沙坑、盪鞦韆、找青蛙的日常對話，請用繁體中文轉寫。"

results = {}
for vid in TARGET_VIDS:
    v = vmap[vid]
    wav_path = os.path.join(WORK_DIR, f"{vid}.wav")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", v["path"],
        "-vn", "-ac", "1", "-ar", "16000", wav_path
    ], check=True)

    vt0 = time.time()
    segments, info = model.transcribe(
        wav_path,
        language="zh",
        beam_size=5,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 400},
        initial_prompt=PROMPT,
        condition_on_previous_text=False,
    )
    segs = []
    for s in segments:
        segs.append({
            "start": round(s.start, 2),
            "end": round(s.end, 2),
            "text": s.text.strip(),
            "avg_logprob": round(s.avg_logprob, 3),
            "no_speech_prob": round(s.no_speech_prob, 3),
            "compression_ratio": round(s.compression_ratio, 2),
        })
    results[vid] = {
        "name": v["name"],
        "source_key": v["source_key"],
        "time_tw": v["time_tw"],
        "duration": v["duration"],
        "elapsed_s": round(time.time() - vt0, 1),
        "segments": segs,
    }
    print(f"[{vid}] {v['name']} ({v['duration']}s) -> {len(segs)} segs in {time.time()-vt0:.1f}s", flush=True)
    for s in segs:
        print(f"   {s['start']:5.1f}-{s['end']:5.1f}s (lp={s['avg_logprob']:5.2f}, nsp={s['no_speech_prob']:.2f}): {s['text']}", flush=True)

out_json = os.path.join(WORK_DIR, "transcripts_large_v3.json")
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print(f"\nALL DONE in {time.time()-t0:.1f}s -> {out_json}", flush=True)

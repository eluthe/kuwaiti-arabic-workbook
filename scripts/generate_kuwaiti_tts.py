#!/usr/bin/env python3
"""
Synthesize authentic Kuwaiti Arabic (Lahja Kuwaitiyya) audio clips for the
Kuwaiti Arabic Workbook using Hamsa's native Kuwaiti dialect TTS API
(dialect="kuw", voices: Hatem [male] & Mai [female]).

Usage:
  # Step 1 (ALWAYS run first): Generate 3 benchmark clips to verify accent
  python3 scripts/generate_kuwaiti_tts.py --test3

  # Step 2 (only after listening & approving the 3 benchmark clips):
  python3 scripts/generate_kuwaiti_tts.py --all

Requires environment variable:
  HAMSA_API_KEY  (Hamsa secret key or project API key; NEVER hardcoded)
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CURRICULUM_PATH = REPO_ROOT / "data" / "curriculum.json"
AUDIO_DIR = REPO_ROOT / "audio"
TEST_DIR = AUDIO_DIR / "test_samples"

HAMSA_V3_URL = "https://api.tryhamsa.com/v3/realtime/tts"
HAMSA_V1_URL = "https://api.tryhamsa.com/v1/realtime/tts"

PRIMARY_SPEAKER = "Mai"
PRIMARY_DIALECT = "kuw"
DIALOGUE_MALE_SPEAKER = "Faisal"
DIALOGUE_MALE_DIALECT = "qat"
BENCHMARK_IDS = ["p02", "p08", "p15"]


def dialogue_voice_for(speaker_label: str) -> tuple[str, str]:
    """Return (speaker, dialect) for a dialogue turn.
    'You' uses clean Gulf male voice Faisal (qat); partner/host turns use native Kuwaiti Mai (kuw).
    """
    s = (speaker_label or "").strip().lower()
    if s == "you":
        return (DIALOGUE_MALE_SPEAKER, DIALOGUE_MALE_DIALECT)
    return (PRIMARY_SPEAKER, PRIMARY_DIALECT)


def call_hamsa_tts(text: str, speaker: str, api_key: str, dialect: str = PRIMARY_DIALECT, endpoint_mode: str = "v3") -> bytes:
    """Call Hamsa realtime TTS API and return raw WAV audio bytes."""
    headers = {
        "Authorization": f"Token {api_key}",
        "Content-Type": "application/json",
        "Accept": "audio/wav, application/octet-stream, */*",
        "User-Agent": "KuwaitiArabicWorkbook/1.0",
    }

    attempts = []
    if endpoint_mode in ("auto", "v3"):
        attempts.append((
            "v3",
            HAMSA_V3_URL,
            {
                "text": text,
                "speaker": speaker,
                "dialect": dialect,
                "mulaw": False,
                "sampleRate": "16k",
                "languageId": "ar",
                "model": "default",
                "casual": True,
                "useNativeEnglish": True,
            },
        ))
    if endpoint_mode in ("auto", "v1"):
        attempts.append((
            "v1",
            HAMSA_V1_URL,
            {
                "text": text,
                "speaker": speaker,
                "dialect": dialect,
                "mulaw": False,
                "sampleRate": "16k",
                "expressiveness": 1,
                "languageId": "ar",
                "model": "default",
            },
        ))

    last_err = None
    for label, url, payload in attempts:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        for retry in range(3):
            req = urllib.request.Request(url, data=body, headers=headers, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=45) as resp:
                    data = resp.read()
                    if not data or len(data) < 256:
                        raise RuntimeError(f"Hamsa {label} returned unexpectedly small response ({len(data)} bytes)")
                    return data
            except urllib.error.HTTPError as e:
                err_body = ""
                try:
                    err_body = e.read().decode("utf-8", errors="replace")[:400]
                except Exception:
                    pass
                last_err = f"HTTP {e.code} on {label}: {err_body}"
                if e.code in (401, 402, 403):
                    raise RuntimeError(last_err) from e
                if e.code in (400, 404, 422) and label == "v3" and endpoint_mode == "auto":
                    print(f"  [info] v3 returned HTTP {e.code}, falling back to v1...", file=sys.stderr)
                    break
                if e.code in (429, 500, 502, 503, 504) and retry < 2:
                    wait = 2.0 * (retry + 1)
                    print(f"  [retry] {last_err}; waiting {wait:.1f}s...", file=sys.stderr)
                    time.sleep(wait)
                    continue
                raise RuntimeError(last_err) from e
            except Exception as e:
                last_err = f"{type(e).__name__} on {label}: {e}"
                if retry < 2:
                    time.sleep(1.5 * (retry + 1))
                    continue
                raise RuntimeError(last_err) from e

    raise RuntimeError(last_err or "Hamsa TTS request failed")


def save_audio(raw_bytes: bytes, out_mp3: Path) -> Path:
    """Convert WAV/audio bytes to compact 96kbps MP3 using ffmpeg."""
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    if shutil.which("ffmpeg"):
        proc = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-i",
                "pipe:0",
                "-codec:a",
                "libmp3lame",
                "-b:a",
                "96k",
                "-ar",
                "24000",
                str(out_mp3),
            ],
            input=raw_bytes,
            capture_output=True,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"ffmpeg failed: {proc.stderr.decode('utf-8', errors='replace')}")
        return out_mp3
    out_wav = out_mp3.with_suffix(".wav")
    out_wav.write_bytes(raw_bytes)
    return out_wav


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate authentic Kuwaiti Arabic TTS via Hamsa API")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--test3", action="store_true", help="Generate only 3 benchmark phrases into audio/test_samples/")
    group.add_argument("--ids", type=str, help="Comma-separated phrase IDs (e.g. p02,p08,p15) into audio/test_samples/")
    group.add_argument("--all", action="store_true", help="Generate all 112 phrases + 15 dialogue lines into audio/")
    parser.add_argument("--endpoint", choices=["auto", "v3", "v1"], default="v3", help="Hamsa realtime TTS route")
    parser.add_argument("--speaker", type=str, default=PRIMARY_SPEAKER, help="Default phrase speaker (Mai)")
    parser.add_argument("--skip-existing", action="store_true", help="Skip files that already exist (for resuming --all)")
    parser.add_argument("--delay", type=float, default=0.70, help="Delay in seconds between API calls (rate limit safety)")
    args = parser.parse_args()

    api_key = os.environ.get("HAMSA_API_KEY", "").strip()
    if not api_key:
        print("ERROR: HAMSA_API_KEY environment variable is not set.", file=sys.stderr)
        return 2

    with CURRICULUM_PATH.open("r", encoding="utf-8") as f:
        curriculum = json.load(f)

    tasks = []
    if args.test3 or args.ids:
        target_ids = BENCHMARK_IDS if args.test3 else [x.strip() for x in args.ids.split(",") if x.strip()]
        phrase_map = {p["id"]: p for p in curriculum["phrases"]}
        for pid in target_ids:
            if pid not in phrase_map:
                print(f"ERROR: Phrase ID {pid} not found in curriculum.json", file=sys.stderr)
                return 1
            p = phrase_map[pid]
            text = (p.get("tts") or p.get("arabic") or "").strip()
            tasks.append((pid, text, args.speaker, PRIMARY_DIALECT, TEST_DIR / f"{pid}.mp3"))
    else:
        for p in curriculum["phrases"]:
            text = (p.get("tts") or p.get("arabic") or "").strip()
            tasks.append((p["id"], text, args.speaker, PRIMARY_DIALECT, AUDIO_DIR / f"{p['id']}.mp3"))
        for dlg in curriculum.get("dialogues", []):
            dlg_id = dlg["id"]
            for idx, line in enumerate(dlg.get("lines", []), start=1):
                text = (line.get("tts") or line.get("arabic") or "").strip()
                spk, dl = dialogue_voice_for(line.get("speaker", ""))
                tasks.append((f"{dlg_id}_{idx}", text, spk, dl, AUDIO_DIR / f"{dlg_id}_{idx}.mp3"))

    print(f"Synthesizing {len(tasks)} Kuwaiti Arabic clip(s) via Hamsa (endpoint={args.endpoint})...", flush=True)
    generated = 0
    skipped = 0
    for idx, (clip_id, text, speaker, dialect, out_path) in enumerate(tasks, start=1):
        if args.skip_existing and out_path.exists() and out_path.stat().st_size > 1000:
            skipped += 1
            continue
        raw = call_hamsa_tts(text, speaker, api_key, dialect=dialect, endpoint_mode=args.endpoint)
        final_path = save_audio(raw, out_path)
        size_kb = final_path.stat().st_size / 1024.0
        print(f"  [{idx}/{len(tasks)}] {clip_id} ({speaker}/{dialect}) -> {final_path.relative_to(REPO_ROOT)} ({size_kb:.1f} KB)", flush=True)
        generated += 1
        if idx < len(tasks) and args.delay > 0:
            time.sleep(args.delay)

    print(f"Done! Generated: {generated}, Skipped: {skipped}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

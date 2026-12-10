import asyncio
import json
import os
import edge_tts

REPO_DIR = "/home/antigravity/eluthe/kuwaiti-arabic-workbook"
DATA_PATH = os.path.join(REPO_DIR, "data", "curriculum.json")
AUDIO_DIR = os.path.join(REPO_DIR, "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

MALE_VOICE = "ar-KW-FahedNeural"
FEMALE_VOICE = "ar-KW-NouraNeural"


async def synth(clip_id: str, voice: str, text: str):
    out = os.path.join(AUDIO_DIR, f"{clip_id}.mp3")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return False
    for attempt in range(4):
        try:
            comm = edge_tts.Communicate(text, voice, rate="-5%")
            await comm.save(out)
            if os.path.exists(out) and os.path.getsize(out) > 500:
                return True
        except Exception as e:
            if attempt == 3:
                raise
            await asyncio.sleep(1.5 * (attempt + 1))
    return False


async def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    jobs = []
    for p in data["phrases"]:
        jobs.append((p["id"], MALE_VOICE, p.get("tts") or p["arabic"]))
    for d in data["dialogues"]:
        for line in d["lines"]:
            voice = FEMALE_VOICE if line.get("gender") == "F" else MALE_VOICE
            jobs.append((line["clipId"], voice, line["arabic"]))

    sem = asyncio.Semaphore(4)

    async def bounded(cid, v, t):
        async with sem:
            return await synth(cid, v, t)

    results = await asyncio.gather(*(bounded(c, v, t) for c, v, t in jobs))
    created = sum(1 for r in results if r)
    total_kb = sum(
        os.path.getsize(os.path.join(AUDIO_DIR, f"{c}.mp3"))
        for c, _, _ in jobs
    ) / 1024
    print(f"Audio ready: {len(jobs)} total clips ({created} newly synthesized). Total size: {total_kb:.1f} KB")


if __name__ == "__main__":
    asyncio.run(main())

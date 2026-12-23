"""
Voice test for Genman.

Run:  python voice_test.py

It asks the online voice list which MALE Tamil and Indian English voices exist,
then saves the same Genman lines in every voice, in two styles, into the
folder voice_samples. Open the folder and listen to the files one by one.

Needs internet. Needs:  pip install edge-tts
"""

import asyncio
from pathlib import Path

import edge_tts

OUTPUT_DIR = Path("voice_samples")

# Same line three ways, so you can hear which text style each voice handles best.
TANGLISH = (
    "Vaa da. Enna scene? Naalaiku exam, innum padikkala. "
    "Theriyum, un face-la syllabus-ae poi sollidhu."
)
TAMIL_SCRIPT = (
    "வா டா. என்ன விஷயம்? நாளைக்கு எக்ஸாம், இன்னும் படிக்கல. "
    "தெரியும், உன் முகத்துலயே தெரியுது."
)

# normal = default voice. deadpan = a bit slower and lower, closer to Genman.
STYLES = {
    "normal": {"rate": "+0%", "pitch": "+0Hz"},
    "deadpan": {"rate": "-10%", "pitch": "-8Hz"},
}


def wanted(voice):
    locale = voice.get("Locale", "")
    is_male = voice.get("Gender") == "Male"
    return is_male and (locale.startswith("ta-") or locale == "en-IN")


async def save_sample(voice_name, text, style_name, label):
    style = STYLES[style_name]
    file_path = OUTPUT_DIR / f"{voice_name}_{label}_{style_name}.mp3"

    try:
        speaker = edge_tts.Communicate(
            text, voice_name, rate=style["rate"], pitch=style["pitch"]
        )
        await speaker.save(str(file_path))
        print(f"  saved  {file_path.name}")
    except Exception as error:
        print(f"  failed {file_path.name}: {error}")


async def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    print("Asking for the voice list...")
    voices = [v for v in await edge_tts.list_voices() if wanted(v)]

    if not voices:
        print("No male Tamil or Indian English voices found. Check your internet.")
        return

    print("Male voices found:")
    for voice in voices:
        print(f"  {voice['ShortName']}  ({voice['Locale']})")

    print("\nCreating samples...")
    for voice in voices:
        name = voice["ShortName"]

        for style_name in STYLES:
            await save_sample(name, TANGLISH, style_name, "tanglish")

            # Tamil voices can also read Tamil script, which sounds more correct.
            if voice["Locale"].startswith("ta-"):
                await save_sample(name, TAMIL_SCRIPT, style_name, "tamilscript")

    print(f"\nDone. Open the folder '{OUTPUT_DIR}' and listen to the files.")


if __name__ == "__main__":
    asyncio.run(main())
"""Genman's sarcasm library. Put ALL your reference json files in knowledge/lines/ (each file is a list
of objects with a "phrase"). Every turn a few lines from different characters are shown to the model."""
import json
import random
from pathlib import Path

FOLDER = Path(__file__).parent / "knowledge" / "lines"
OLD_FILE = Path(__file__).parent / "knowledge" / "references.json"

# Soft or childish characters do not fit Genman's aura. Delete a name here to allow it again.
EXCLUDE_CHARACTERS = {"shinchan", "nobita", "hattori", "doraemon", "ben", "goku", "yuji", "mob", "thorfinn", "thors", "rem", "armin", "jackie"}
# Lines containing these sound like an aunty or a formal speech, not a friend.
BAD_PARTS = ("paavi", "muttaalthanam", "loosu paya", "thiramai", "saami", "sangadhi", "uruttu", "arivu", "panreengale", "reengale", " ma!", " ma.", " ma ", "unga ", "neenga ")

# Old-school comedy files make Genman sound like a boomer, so they are skipped.
SKIP_FILES = {"tamil_comedy.json", "references.json"}

_recent = []


def _character(item):
    name = str(item.get("character") or item.get("claimed_source") or "GENMAN")
    return name.split(" - ")[0].split(",")[0].split("(")[0].strip()


def _load():
    items = []
    paths = [p for p in sorted(FOLDER.glob("*.json")) if p.name not in SKIP_FILES]

    for path in paths:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as error:
            print(f"[lines] skipped {path.name}: {error}")
            continue

        for item in data if isinstance(data, list) else []:
            phrase = str(item.get("phrase", "")).strip()
            character = _character(item)
            first_name = character.lower().split()[0] if character else ""

            if not phrase or first_name in EXCLUDE_CHARACTERS:
                continue
            if any(bad in phrase.lower() + " " for bad in BAD_PARTS):
                continue

            items.append({
                "phrase": phrase.rstrip("!.") if phrase.endswith(("!", ".")) and len(phrase) < 14 else phrase,
                "character": character,
                "situation": item.get("situation", ""),
            })

    unique = {i["phrase"].lower(): i for i in items}
    return list(unique.values())


LINES = _load()


def pick_lines(count=8):
    """Different characters each time, never the same line twice in a row."""
    pool = [l for l in LINES if l["phrase"] not in _recent] or LINES
    by_character = {}
    for line in pool:
        by_character.setdefault(line["character"], []).append(line)

    names = list(by_character)
    random.shuffle(names)
    chosen = [random.choice(by_character[n]) for n in names[:count]]

    _recent.extend(l["phrase"] for l in chosen)
    del _recent[:-30]
    return chosen
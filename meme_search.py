import json
import re
from pathlib import Path

KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"
KNOWLEDGE_FILES = ["memes.json", "slang.json", "trends.json"]

# A match needs at least this score, so one random word does not pull in a meme.
MIN_SCORE = 3

NAME_MATCH_SCORE = 6
PHRASE_TRIGGER_SCORE = 4
WORD_TRIGGER_SCORE = 3


def normalize(text):
    """Lowercase and split into plain word tokens."""
    return re.findall(r"\w+", text.lower())


def load_entries():
    """Read every knowledge file once. Empty or broken files are skipped."""
    entries = []

    for file_name in KNOWLEDGE_FILES:
        path = KNOWLEDGE_DIR / file_name

        if not path.exists() or path.stat().st_size == 0:
            continue

        try:
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (json.JSONDecodeError, OSError):
            print(f"[meme_search] could not read {file_name}, skipping it")
            continue

        for item in data:
            item["_name_phrase"] = " ".join(normalize(item["name"]))
            item["_triggers"] = [
                " ".join(normalize(trigger))
                for trigger in item.get("triggers", [])
                if normalize(trigger)
            ]
            entries.append(item)

    return entries


ENTRIES = load_entries()


def reload_knowledge():
    """Call this after editing the json files while the app is running."""
    global ENTRIES
    ENTRIES = load_entries()


def search_memes(user_message, limit=2):
    tokens = normalize(user_message)

    if not tokens:
        return []

    token_set = set(tokens)
    padded_text = " " + " ".join(tokens) + " "

    results = []

    for item in ENTRIES:
        score = 0

        if item["_name_phrase"] and f" {item['_name_phrase']} " in padded_text:
            score += NAME_MATCH_SCORE

        for trigger in item["_triggers"]:
            if " " in trigger:
                if f" {trigger} " in padded_text:
                    score += PHRASE_TRIGGER_SCORE
            elif trigger in token_set:
                score += WORD_TRIGGER_SCORE

        if score >= MIN_SCORE:
            results.append((score, item))

    results.sort(key=lambda pair: pair[0], reverse=True)

    return [item for score, item in results[:limit]]
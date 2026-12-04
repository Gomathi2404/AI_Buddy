
import json
import re
from pathlib import Path

MEME_FILE = Path(__file__).parent / "knowledge" / "memes.json"

STOP_WORDS = {
    "is", "a", "an", "the", "am", "are",
    "was", "were", "in", "on", "of", "to",
    "and", "or", "i", "you", "me", "my"
}


def load_memes():
    with open(MEME_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def get_words(text):
    return set(re.findall(r"\w+", text.lower()))


def search_memes(user_message):
    memes = load_memes()

    query_words = get_words(user_message) - STOP_WORDS
    results = []

    if not query_words:
        return results

    for meme in memes:
        name_words = get_words(meme["name"])
        context_words = get_words(
            meme["meaning"] + " " + meme["usage"]
        )

        score = (
            len(query_words & name_words) * 3
            + len(query_words & context_words)
        )

        if score > 0:
            results.append((score, meme))

    results.sort(key=lambda item: item[0], reverse=True)

    return [meme for score, meme in results]

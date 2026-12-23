"""
Flavor and reference lines for Genman.

flavor_lines.json : original lines that show Genman's attitude (deadpan + sharp).
                    A few random ones are shown to the model as inspiration when
                    the message does not match a reply_bank situation.
references.json   : movie-style slang phrases. Rarely used (REFERENCE_CHANCE),
                    and Genman never names a movie, actor or character unless the
                    entry has "verified": true. Verify with your friend first.

Neither file is a message -> reply pair, and recently shown lines are skipped,
so nothing repeats in a way users can spot.
"""

import json
import random
from collections import deque
from pathlib import Path

KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"

# Chance per normal reply that one slang punchline is offered to the model.
REFERENCE_CHANCE = 1.0

_recent_flavor = deque(maxlen=30)
_recent_references = deque(maxlen=8)


def _load(file_name):
    path = KNOWLEDGE_DIR / file_name

    if not path.exists() or path.stat().st_size == 0:
        return []

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        print(f"[flavor] could not read {file_name}, skipping it")
        return []


FLAVOR = _load("flavor_lines.json")
REFERENCES = _load("references.json")


def pick_flavor(count=4):
    pool = [item for item in FLAVOR if item["text"] not in _recent_flavor]

    if len(pool) < count:
        pool = list(FLAVOR)

    chosen = random.sample(pool, min(count, len(pool)))

    for item in chosen:
        _recent_flavor.append(item["text"])

    return chosen


def maybe_pick_reference():
    if not REFERENCES or random.random() >= REFERENCE_CHANCE:
        return None

    pool = [item for item in REFERENCES if item["phrase"] not in _recent_references]

    if not pool:
        pool = list(REFERENCES)

    chosen = random.choice(pool)
    _recent_references.append(chosen["phrase"])

    return chosen
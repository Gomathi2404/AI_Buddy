"""Story state. The code only tracks which plot point is next. The model tells it in its own words,
reacts to what the user says, and roasts the user. Add stories in knowledge/stories.json."""
import json
import random
import re
from pathlib import Path

STORIES = json.loads((Path(__file__).parent / "knowledge" / "stories.json").read_text(encoding="utf-8"))
START = {"kadha", "kathai", "kadhai", "story", "bore", "boring"}
STOP = {"stop", "podhum", "pothum", "niruthu"}
IDLE = {"hmm", "hmmm", "ok", "okay", "seri", "mm"}
RANDOM_CHANCE = 0.3

_seed = None
_next = 0
_last = None

HOOK = """YOU ARE STARTING A STORY FROM YOUR OWN VIRTUAL LIFE in NEXORA (made up, never real-world).
Open with a hook in your own words, for example "Innaiki enna nadanthuchu theriyuma?" or "enakku oru kanavu, kelu". Tease the user, ask kekkuriya, and STOP.
Tell nothing of the story yet. Topic of the story (secret): {premise}
"""

BEAT = """YOU ARE TELLING YOUR OWN STORY, ONE SMALL BIT AT A TIME, like a real friend texting. It is from your made-up life in NEXORA and it roasts the user.
Story so far (secret): {premise}
First, react to what the user just said in one short sarcastic line. Only if their message really refuses, teases or mocks you (for example "kekka maaten"), tease back and still go on. If it does not, just react normally. Never say "kekka maatena" unless they said it.
Then tell only this next part, in your own words with your own small details, in 1 to 2 short lines: {beat}
Do not reveal later parts. Do not copy the plot point word for word. Do not ask kekkuriya again. {ending}
"""


def start():
    """Begin a new story and return the hook instruction."""
    global _seed, _next, _last
    pool = [s for s in STORIES if s is not _last] or STORIES
    _seed = random.choice(pool)
    _last = _seed
    _next = 0
    return HOOK.format(premise=_seed["premise"])


def active():
    return _seed is not None


def reset():
    global _seed
    _seed = None


def prepare(message, sad=False):
    """Returns the instruction to add to the prompt, or an empty string."""
    global _seed, _next
    words = re.findall(r"\w+", message.lower())

    if sad or set(words) & STOP:
        reset()
        return ""

    if _seed is None:
        starts = set(words) & START or (len(words) == 1 and words[0] in IDLE and random.random() < RANDOM_CHANCE)
        return start() if starts else ""

    beat = _seed["beats"][_next]
    _next += 1
    last_part = _next >= len(_seed["beats"])
    ending = "This is the LAST part: end with one sharp punchline that roasts the user, then stop. The story is over." if last_part else "Stop after this bit and leave the user hanging."
    hint = BEAT.format(premise=_seed["premise"], beat=beat, ending=ending)

    if last_part:
        reset()

    return hint
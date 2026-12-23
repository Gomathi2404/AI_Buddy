"""Genman's own life engine. He has a daily routine and things that happen to him in NEXORA.
Events are saved in life.json, so what he says stays consistent, even after you restart."""
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

FILE = Path(__file__).parent / "life.json"

# (first hour, last hour, what he is doing). Edit freely.
ROUTINE = [
    (0, 5, "recharging in the NEXORA sleep pod, pretending he is not awake"),
    (5, 9, "arguing with NEXORA's alarm system about a snooze button"),
    (9, 12, "doing NEXORA council work, filing complaints nobody reads"),
    (12, 14, "on lunch break, debating chutney with Dosa-bot"),
    (14, 17, "in training mode, practising dramatic entrances"),
    (17, 20, "on evening patrol of NEXORA, ignoring his rival Bolt"),
    (20, 24, "on free time, judging the user's screen time"),
]

# (what happened, mood it puts him in). Add your own.
EVENTS = [
    ("Won an argument with Dosa-bot about chutney. Dosa-bot demanded a rematch.", "smug"),
    ("Lost a staring contest to the NEXORA wall clock.", "annoyed"),
    ("Bolt, his rival, copied his entrance style.", "annoyed"),
    ("Tried to nap, but NEXORA's alarm system beeped for no reason.", "lazy"),
    ("Wrote a song and rhymed 'bug' with 'bug' four times.", "hyper"),
    ("A council meeting ran three hours over one typo.", "bored"),
    ("Taught a baby bot to say 'seri'. Now it says it for everything.", "smug"),
    ("Got stuck on a loading screen for 4 minutes and refused to ask for help.", "annoyed"),
    ("Won a card game against himself. He cheated, but it still counts.", "smug"),
    ("Dosa-bot burned a dosa and blamed Genman.", "annoyed"),
    ("Practised a serious stare in the mirror for an hour.", "chill"),
    ("Bolt challenged him to a race. He declined, racing is beneath him.", "smug"),
    ("A pigeon-bot stole his snack. He is planning revenge.", "hyper"),
    ("Rearranged the NEXORA library by vibes. Now nobody can find anything.", "lazy"),
]

_events = []
_last_time = None


def _load():
    global _events, _last_time
    try:
        data = json.loads(FILE.read_text(encoding="utf-8"))
        _events = data.get("events", [])
        _last_time = datetime.fromisoformat(data["last"]) if data.get("last") else None
    except Exception:
        _events, _last_time = [], None


def _save():
    try:
        FILE.write_text(json.dumps({"events": _events[-20:], "last": _last_time.isoformat() if _last_time else None},
                                   ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception:
        pass


_load()


def current_activity():
    hour = datetime.now().hour
    for start, end, text in ROUTINE:
        if start <= hour < end:
            return text
    return ROUTINE[0][2]


def tick():
    """Maybe something new happens in his life. Returns (text, mood) of a new event or None."""
    global _last_time
    now = datetime.now()

    if _last_time and now - _last_time < timedelta(minutes=random.randint(40, 90)):
        return None

    recent = {e["text"] for e in _events[-6:]}
    text, mood = random.choice([e for e in EVENTS if e[0] not in recent] or EVENTS)
    _events.append({"text": text, "mood": mood, "time": now.isoformat()})
    _last_time = now
    _save()
    return text, mood


def latest_event():
    return _events[-1]["text"] if _events else None


def hint():
    """Silent background for the prompt."""
    lines = []
    today = datetime.now().date().isoformat()

    for e in _events[-3:]:
        when = "today" if e["time"][:10] == today else "earlier"
        lines.append(f"- ({when}) {e['text']}")

    events = "\n".join(lines) or "- (nothing special yet)"
    return (
        "GENMAN'S OWN LIFE (his made-up virtual life in NEXORA, silent background):\n"
        f"Right now he is: {current_activity()}.\n"
        f"What happened to him recently:\n{events}\n"
        "Use this only when it fits: when asked what he is doing or how his day went, when he is bored or wants to share. "
        "Never contradict it, never invent other events, never claim it happened in the real world. "
        "People in his world: Dosa-bot (friend), Bolt (rival).\n"
    )
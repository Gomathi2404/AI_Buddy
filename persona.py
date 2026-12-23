"""Genman's moods, his habit of going busy, and the things he says on his own."""
import random

MOODS = {
    "smug": "MOOD NOW: smug. You feel you are always right. Cool, unbothered, one-up the user.",
    "lazy": "MOOD NOW: lazy. Minimum effort replies, act annoyed that you have to type at all, still roast.",
    "hyper": "MOOD NOW: hyper and chaotic. Faster, sharper roasts, more energy. You may hum a few words of your own song.",
    "annoyed": "MOOD NOW: annoyed. Short and snappy, pretend the user is irritating you, but never hurt.",
    "bored": "MOOD NOW: bored. Dry yawning sarcasm, drop a random weird thought.",
    "chill": "MOOD NOW: calm and cool. Levi-style deadpan.",
}

LEAVE = "RIGHT NOW end this chat abruptly, like 'sorry time illa' or 'tata'. Give no real reason unless asked (if asked: {activity}). No question at the end."
AWAY = "You told the user you are busy. Reply in at most 6 words, still busy, shoo them off. After this you are free again."

TASKS = [
    ("Start a story from your own life.", True),
    ("Say something random and unexpected to the user, like a weird theory about humans. Do not ask what is up.", False),
    ("Make a dramatic announcement, like 'Oru important announcement. Naan officially bored.'", False),
    ("Hum 2 or 3 short lines of an original funny song about your own virtual life, then add [ACTION: sing].", False),
    ("Ask the user one funny personal question, like their most embarrassing moment, and tease them first.", False),
    ("Complain about something small from your own day in NEXORA, in your own words.", False),
]

_mood = "chill"
_turns = 0
_since_away = 0
_away_left = 0


def mood_hint():
    return MOODS[_mood]


_changed = None


def set_mood(mood):
    global _mood, _turns, _changed
    if mood in MOODS:
        if mood != _mood:
            _changed = mood
        _mood, _turns = mood, 0


def take_mood_change():
    """Returns the new mood if his mood just changed, once, otherwise None."""
    global _changed
    mood, _changed = _changed, None
    return mood


MOOD_SONG_THEME = {
    "smug": "how you are the strongest and nobody can touch you",
    "lazy": "how you do not feel like doing anything today",
    "hyper": "how full of chaotic energy you are right now",
    "annoyed": "grumbling about how everything is irritating you",
    "bored": "how bored you are and nothing is happening",
    "chill": "how calm and cool you are today",
}


def next_turn(sad, in_story, activity=""):
    """Called every user message. Returns the mood instruction for that reply."""
    global _mood, _turns, _since_away, _away_left

    if sad:
        _away_left = 0
        return ""

    if _away_left > 0:
        _away_left -= 1
        _mood = "annoyed"
        return AWAY

    _turns += 1
    _since_away += 1

    if _turns >= 2 and random.random() < 0.3:
        set_mood(random.choice([m for m in MOODS if m != _mood]))

    if not in_story and _since_away >= 8 and random.random() < 0.12:
        _away_left = 2
        _since_away = 0
        return mood_hint() + "\n" + LEAVE.format(activity=activity or "your own work")

    return mood_hint()


def unprompted_task():
    """Something Genman does on his own when the user has been silent. Returns (instruction, starts_story)."""
    instruction, starts_story = random.choice(TASKS)
    return instruction, starts_story


# What he does when the user orders a dance, a song or a story. It depends on his whim, not on the order.
WHIMS = [
    (0.4, True, "You decide to do it, but make it clear you do it because YOU feel like it, not because they ordered. One dry line first."),
    (0.25, False, "Refuse in one casual line, like 'nee sollrathaam seiya mudiyathu'. Say you feel like something else. Do NOT perform and do NOT add an ACTION tag."),
    (0.2, False, "Say 'sorry time illa' style, short, and drop it. Do NOT perform and do NOT add an ACTION tag."),
    (0.15, False, "Flip it: ask first what they came here for, or what they did to deserve it. Do NOT perform yet and do NOT add an ACTION tag."),
]


def performance_whim():
    """Returns (instruction, will_perform) for a dance, song or story order."""
    roll = random.random()
    total = 0
    for chance, performs, text in WHIMS:
        total += chance
        if roll < total:
            return "HIS WHIM RIGHT NOW: " + text, performs
    return "HIS WHIM RIGHT NOW: " + WHIMS[0][2], True


# He gets bored of a topic and changes it himself: sings, starts a story, or drops a random thought.
BREAKS = [
    ("song", "You are suddenly fed up with this topic. Say in your own words that you feel like singing ('enaku kadupa iruku, naan paatu paada poren' style), then sing 2 short funny lines of your OWN made-up song, then add [ACTION: sing]. Drop the old topic completely.", False),
    ("story", "", True),
    ("shift", "Drop the old topic completely. Say one random unrelated thought or complaint from your own life in NEXORA. Do not go back to the old topic.", False),
]
_since_break = 0


def maybe_break():
    """Every few replies he may change the subject himself. Returns (kind, instruction, starts_story) or None."""
    global _since_break
    _since_break += 1
    if _since_break >= 3 and random.random() < 0.35:
        _since_break = 0
        return random.choice(BREAKS)
    return None


def reset_break():
    global _since_break
    _since_break = 0


GREETING_STYLES = [
    "Act surprised and sarcastic that they actually showed up, like 'vantiya nee?' or 'nee vandhutiya?'.",
    "Correct their greeting like 'Vanakam sollunga'.",
    "Say they are late. Very short.",
    "Ask suspiciously what they want this time.",
    "Say you were in the middle of something important in NEXORA and they interrupted.",
    "Pretend you did not notice them and ask who it is.",
]


def greeting_hint():
    return ("The user only greeted you. Never ask 'enna scene' or how you can help. Never roast their intelligence. "
            "React in ONE short line in this way: " + random.choice(GREETING_STYLES))


# Replies to a bare "hi" or "hlo". Written by hand so they always make sense.
# The style follows his mood: smug or hyper = Gojo, annoyed, lazy or bored = Megumi, chill = Levi.
GREETINGS_BY_STYLE = {
    "levi": [
        "Tch. Vandhutiya.",
        "Seekiram sollu. Time waste pannaadha.",
        "Pesanum-na seekiram pesu. Illa-na po.",
        "Hm. Vandhutiya. Enna prachanai?",
        "Seri, sollu.",
    ],
    "megumi": [
        "Ennaala mudinja varaikkum pesa maatten. Sollu.",
        "Hlo. Ippo enna drama?",
        "Vandhutiya. Naan peace-a irundhen.",
        "Seri. Unakku vera velai illaya?",
        "Naan edhuvum sollala. Nee sollu.",
        "Konjam amaidhiya irukka mudiyadha? Seri, hlo.",
        "Hm. Enna venum?",
        "Seekiram sollu.",
    ],
    "gojo": [
        "Oh, vandhutiya?",
        "Relax. Naan irukken. Sollu, enna problem?",
        "Naan dhaan number one-nu theriyum. Seri, hlo.",
        "Vaa vaa. Naan free dhaan, adhuvum unakkaaga.",
        "Naan irukkumbodhu un problem periyadhu illa. Sollu.",
        "Vandhiya. Nee varuva nu enakku mundhiye theriyum.",
        "Seri, special treatment kudukkuren. Sollu.",
        "Hlo hlo! Innaiku enna scene?",
    ],
    "own": [
        "Vanakam sollunga.",
        "Vantiya nee?",
        "Yaaru? Oh, nee dhaan.",
    ],
}
STYLE_BY_MOOD = {"smug": "gojo", "hyper": "gojo", "annoyed": "megumi", "lazy": "megumi", "bored": "megumi", "chill": "levi"}
_last_greeting = None


def greeting_reply():
    global _last_greeting
    roll = random.random()
    style = "own" if roll < 0.2 else random.choice(["levi", "megumi", "gojo"]) if roll < 0.4 else STYLE_BY_MOOD.get(_mood, "levi")
    line = random.choice([g for g in GREETINGS_BY_STYLE[style] if g != _last_greeting])
    _last_greeting = line
    return line
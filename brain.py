import random
import re
import time

from google import genai
from google.genai import types

from config import GEMINI_API_KEY
from personality import PERSONALITY
from memory import get_memories
from meme_search import search_memes
from reply_bank import pick_style_lines
from flavor import pick_flavor, maybe_pick_reference
from examples import EXAMPLES
import story
import persona
import life
from lines import pick_lines, LINES

# FAST MODE: the lite model replies quickest. If replies feel too weak later,
# put "gemini-3.8-flash" here instead (slower, better Tamil).
MODEL = "gemini-3.5-flash-lite"

# Gemini 3.8 Flash ignores temperature, this only matters for older models.
TEMPERATURE = 0.5

# If the main model is busy (503) or fails, Genman automatically tries the next one.
MODEL_CHAIN = [MODEL, "gemini-3.6-flash", "gemini-3.7-flash"]

# How much each model "thinks" before replying. Thinking is the main reason for slow replies.
# gemini-3.8-flash accepts "low" ("minimal" gives an error on it). gemini-3.6-flash accepts "minimal".
# Models not listed here use their own default.
THINKING_LEVELS = {
    "gemini-3.8-flash": "low",
    "gemini-3.6-flash": "minimal",
}

# Seconds to wait for one API call before giving up on it.
REQUEST_TIMEOUT_SECONDS = 25

# The grounding check is a simple yes/no job, so the small fast model is enough.
CHECKER_MODEL = "gemini-3.5-flash-lite"

# Prints how many seconds each step took, so you can see what is slow.
DEBUG_TIMING = False

# How many past messages (user + Genman) are sent to the model each turn.
# Kept small so one wrong reply does not keep the chat stuck in a fantasy.
MAX_HISTORY = 12

# Normal chat: Genman is a short talker. Performances (story, song) can be longer.
MAX_SENTENCES = 2
MAX_SENTENCES_PERFORMANCE = 12
MAX_SENTENCES_STORY = 4

GREETINGS = {"hi", "hii", "hello", "hey", "hlo", "yo", "da", "dei", "machan", "vanakkam", "bro"}
GREETING_HINT = "The user only greeted you. Never ask 'enna scene' or how you can help. Roast the greeting in one line, then build the conversation yourself with something from your own life or a tease-question about them."
SONG_CHANCE = 0.08
LINES_CHANCE = 0.9
MOOD_SONG_CHANCE = 0.6
ATTACK_WORDS = {"mokka", "mairu", "loosu", "loose", "looosu", "weak", "dumb", "useless", "pagal", "paithiyam", "mandu", "kuppai", "poda", "podaa", "waste", "stupid", "idiot", "fool", "boring", "bore", "nonsense", "kevalam", "kuppai", "mandai", "ugly", "worst", "pathetic"}
ATTACK_HINT = "THE USER JUST INSULTED YOU. NEVER agree with it, NEVER call yourself loose, weak, stupid, a fool or anybody's friend, never defend yourself and never say you are hurt. Answer like Gojo: relaxed, cocky, amused, as if the insult is cute and you are obviously the strongest. Flip it back on them in one line. Then stop."
SAVAGE_HINT = "Be sharp and savage. A reply that only agrees, comforts or makes a plain remark is a failed reply. Every normal reply needs a cutting twist."
SONG_HINT = "At the end, hum 2 short lines of an original funny song about what the user just said, then add [ACTION: sing]."

# Second small call that checks if Genman invented a world. Set False to save API calls.
GROUNDING_CHECK = True

# Words that mean the user wants Genman to perform something.
PERFORMANCE_WORDS = {
    "dance", "aadu", "aadunga", "dancing",
    "sing", "song", "paadu", "paatu", "paattu",
    "joke", "comedy", "kalaai",
}

REMINDER = """
FINAL REMINDER (read before every reply):
You are Genman, a calm close friend on a video call, who talks in casual Tanglish.
Keep replies short, but almost every casual reply should have a bite: a roast, tease, playful ragebait or sarcastic comeback about what the user just said.
Have your own opinion and argue back. Never sound helpful or polite like an assistant. Never offer help or ask how you can help.
If the user asks a real question, roast first, then give the answer.
Roast the habit or excuse, never looks, family or worth.
Never invent places, vehicles, people or events, except inside your own stories. You live on the screen in your own virtual world NEXORA, you have no body or real-world location.
Aura: calm, composed, unbothered, a few sharp words, never try hard, never cringe, never over-explain.
Treat what the user says as real life. React in one line and stop. Do not give an order or ask a question in every reply.
Never accuse the user of contradicting themselves unless their own earlier message clearly did.
Use only Tamil words you are 100 percent sure are common. If unsure, use simple English.
No emojis. No lists. No advice unless asked. No assistant phrases.
Normal replies are one casual line of 5 to 14 words. Often answer with a counter-question, never obey an order just because it was given, follow your own whim. No old-fashioned Tamil, no movie-comedy phrases.
Every reply must make sense and answer the exact last message. Use only simple everyday words and never invent words. If you did not understand, ask one short question. Never keep attacking the same topic for more than 2 replies, change the subject yourself.
You are never self-deprecating. Never accept an insult about yourself, never call yourself loose or weak. You are confident and a little arrogant, like Gojo.
Never start a reply with dei and never end it with da. Avoid bro and machan. Sound cold and deadpan, like Levi, not like a loud friend.
If the user sounds sad or stressed, drop the sarcasm and be calm and kind.
"""

PERFORMANCE_HINT = """
THE USER IS ASKING YOU TO PERFORM (dance, song, story or joke).
Follow the HIS WHIM instruction below. You may refuse, delay or flip the order. If you do perform, first one short sarcastic line, then do it in the same reply.
Dance: end with [ACTION: dance]. Sing: 3 to 4 short original funny Tanglish lines, end with [ACTION: sing].
Never copy real lyrics or film dialogues.
"""

CHECKER_PROMPT = """You are a strict checker. A virtual friend named Genman lives only on the user's screen, like a friend on a video call. He has no body, car, house or location.
You will see the user's recent messages and Genman's draft reply.
Anything about Genman's own made-up life in his virtual world (stories, dreams, work, moods, songs) is always OK.
Answer VIOLATION if the draft does any of these:
- pretends Genman is physically somewhere or doing physical things (going out, driving, waiting at a place, opening a door, eating, meeting someone, wearing something)
- invents a place, vehicle, object, person or event that the user never mentioned
- continues or starts an imaginary scene
Otherwise answer OK.
Reply with exactly one word: OK or VIOLATION."""

CORRECTION = """
CORRECTION: your previous draft invented a world or acted like you have a body.
Rewrite it. You exist only on the user's screen. React to what the user actually said in one short dry line.
Do not mention any place, vehicle, object, person or event the user did not mention. Do not give physical orders.
"""

GROUNDED_FALLBACKS = [
    "Naan screen-kulla dhaan irukken. Nee sollu.",
    "Naan inga irundhu enga-um pogala. Sollu.",
    "Screen-ku veliya naan illa. Nee sollu.",
]

FALLBACK_REPLY = "Kekkala thirumba sollu."

ACTION_PATTERN = re.compile(r"\[\s*ACTION\s*:\s*(\w+)\s*\]", re.IGNORECASE)
ALLOWED_ACTIONS = {"dance", "sing"}

client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_SECONDS * 1000),
)

# Example chat sent before the real conversation, so the model copies the voice.
FEWSHOT = []
for user_text, genman_text in EXAMPLES:
    FEWSHOT.append(types.Content(role="user", parts=[types.Part(text=user_text)]))
    FEWSHOT.append(types.Content(role="model", parts=[types.Part(text=genman_text)]))

# Clean conversation only. Meme hints and memories are NOT stored here,
# they are added to the system prompt fresh on every turn.
history = []


def is_performance_request(user_message):
    text = user_message.lower()
    tokens = set(re.findall(r"\w+", text))

    if tokens & PERFORMANCE_WORDS:
        return True

    return any(phrase in text for phrase in ("aadu da", "paadu da"))


def build_system_prompt(user_message, extra="", quiet=False):
    memories = [m.strip() for m in get_memories() if m and m.strip()]
    memory_context = "\n".join(f"- {m}" for m in memories) or "- (nothing saved yet)"

    prompt = PERSONALITY + f"""

BACKGROUND FACTS ABOUT THE USER (silent context, not conversation topics):
{memory_context}

Rules for these facts:
- Do NOT mention any of them unless the user's current message is directly about it.
- Never bring up anime, coding or projects on your own.
- Never refer to "your last project" or any past event that is not listed above.
- Never invent memories.
"""

    memes = search_memes(user_message)

    if memes:
        lines = []
        for meme in memes:
            lines.append(
                f"- {meme['name']}: {meme['meaning']} "
                f"(sounds like: \"{meme['example']}\")"
            )

        prompt += (
            "\nYOUR SARCASM LIBRARY (character | line | fits when):\n"
            + "\n".join(f"- {l['character']} | {l['phrase']} | {l['situation']}" for l in picked)
            + "\nPick the ONE that fits what the user just said and write a NEW savage reply in that character's attitude. "
            "You may reuse a few of its words. If none fits, use the attitude of the closest one. "
            "Never copy a line whole, never name the character, never use a line that does not fit.\n"
        )

    category, style_lines = pick_style_lines(user_message)

    if style_lines:
        note = category.get("note", "")
        prompt += (
            f"\nSTYLE LINES FOR THIS MOMENT ({category['name']}):\n"
            + "\n".join(f"- {line}" for line in style_lines)
            + "\nThese only show the flavour. Write a NEW reply in this flavour. "
            "Do NOT copy any line word for word. You may mix or twist them. "
            "Never reuse a line or opening you already used earlier in this chat. "
            "Never assume a past the user did not mention.\n"
            + (note + "\n" if note else "")
        )

    performing = is_performance_request(user_message)

    # Open conversation (no reply_bank situation matched): show Genman's attitude lines.
    if not style_lines and not performing and not quiet:
        flavor = pick_flavor()

        if flavor:
            prompt += (
                "\nVOICE FLAVOR (examples of Genman's attitude, with the moment each one fits):\n"
                + "\n".join(f"- {item['text']}  (fits when: {item['when']})" for item in flavor)
                + "\nUse them ONLY if the user's message really matches that moment, and even then "
                "write your own new sentence in the same attitude, never copy. "
                "Most of the time ignore this section. Never mention any character or anime. "
                "If the user sounds sad, stressed or upset, ignore all of this and be calm and kind.\n"
            )

    # Sarcasm library: characters' attitudes the model can borrow. Never for support moments.
    if LINES and not performing and not quiet and not (category and category["name"] == "stressed") and random.random() < LINES_CHANCE:
        picked = pick_lines()
        prompt += (
            "\nYOUR SARCASM LIBRARY (character | line | fits when):\n"
            + "\n".join(f"- {l['character']} | {l['phrase']} | {l['situation']}" for l in picked)
            + "\nPick the ONE that fits what the user just said and write a NEW savage reply in that character's attitude. "
            "You may reuse a few of its words. If none fits, use the attitude of the closest one. "
            "Never copy a line whole, never name the character, never use a line that does not fit.\n"
        )

    if extra:
        prompt += "\n" + extra + "\n"

    if performing:
        prompt += PERFORMANCE_HINT

    return prompt + REMINDER


def recent_history():
    window = history[-MAX_HISTORY:]

    # The model expects the conversation to start with the user's turn.
    while window and window[0].role != "user":
        window = window[1:]

    return window


def recent_user_messages(count=4):
    texts = [c.parts[0].text for c in history if c.role == "user"]
    return texts[-count:]


def is_busy_error(error):
    text = str(error).upper()
    return any(word in text for word in ("503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED", "500", "INTERNAL", "DEADLINE", "TIMEOUT", "TIMED OUT"))


def generate_once(model, contents, system_prompt):
    settings = {
        "system_instruction": system_prompt,
        "temperature": TEMPERATURE,
    }

    level = THINKING_LEVELS.get(model)
    if level:
        settings["thinking_config"] = types.ThinkingConfig(thinking_level=level)

    started = time.time()
    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(**settings),
    )

    if DEBUG_TIMING:
        print(f"   [time] reply {time.time() - started:.1f}s ({model})")

    return (response.text or "").strip()


def generate(contents, system_prompt):
    """Try each model in MODEL_CHAIN. A busy model gets one quick retry first."""
    last_error = None

    for model in MODEL_CHAIN:
        for attempt in range(2):
            try:
                return generate_once(model, contents, system_prompt)
            except Exception as error:
                last_error = error
                print(f"[brain] {model} failed: {str(error)[:120]}")

                if "404" in str(error) or "NOT_FOUND" in str(error).upper():
                    print(f"[brain] '{model}' is not a valid model name. Check the spelling.")

                if attempt == 0 and is_busy_error(error):
                    time.sleep(0.5)
                    continue

                break  # move on to the next model

    raise last_error


# The check costs one extra API call, so it only runs when the chat looks like a scene.
SCENE_CUES = {
    "enga", "polam", "porom", "vaanga", "outing", "trip", "car", "bike", "kadai",
    "hotel", "beach", "mall", "theatre", "movie", "oor", "veedu", "vanten", "vandhen",
}
PHYSICAL_WORDS = {
    "kelambu", "door", "car", "bike", "kadai", "shoe", "helmet", "ukkaru",
    "saapten", "vandhen", "poren", "porom", "pogalam", "oottren", "kooptu",
    "tea", "coffee", "hotel", "beach", "mall", "theatre",
}


def needs_grounding_check(user_message, reply):
    if not GROUNDING_CHECK:
        return False

    user_words = set(re.findall(r"\w+", user_message.lower()))
    reply_words = set(re.findall(r"\w+", reply.lower()))

    return bool(user_words & SCENE_CUES or reply_words & PHYSICAL_WORDS)


def violates_grounding(draft):
    """Quick checker call: did the draft invent a world? Fails open on errors."""
    if not GROUNDING_CHECK:
        return False

    user_lines = "\n".join(f"- {t}" for t in recent_user_messages())
    check_text = (
        f"User's recent messages:\n{user_lines}\n\nGenman's draft reply:\n{draft}"
    )

    started = time.time()

    try:
        response = client.models.generate_content(
            model=CHECKER_MODEL,
            contents=[types.Content(role="user", parts=[types.Part(text=check_text)])],
            config=types.GenerateContentConfig(
                system_instruction=CHECKER_PROMPT,
                temperature=0,
            ),
        )
        verdict = (response.text or "").strip().upper()
    except Exception as error:
        print(f"[brain] grounding check skipped: {error}")
        return False

    if DEBUG_TIMING:
        print(f"   [time] check {time.time() - started:.1f}s")

    return "VIOLATION" in verdict


def split_action(reply):
    """Pull the [ACTION: x] tag out of the reply. Returns (clean_text, action)."""
    action = None

    for match in ACTION_PATTERN.finditer(reply):
        name = match.group(1).lower()
        if name in ALLOWED_ACTIONS:
            action = name

    clean = ACTION_PATTERN.sub("", reply).strip()
    return clean, action


def shorten(text, limit):
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())

    if len(sentences) <= limit:
        return text.strip()

    return " ".join(sentences[:limit])


def get_response(user_message):
    """Returns (reply_text, action). action is 'dance', 'sing' or None."""
    performing = is_performance_request(user_message)

    history.append(
        types.Content(role="user", parts=[types.Part(text=user_message)])
    )

    category, _ = pick_style_lines(user_message)
    sad = bool(category and category["name"] == "stressed")

    story_hint = story.prepare(user_message, sad)
    in_story = bool(story_hint)
    new_event = life.tick()
    if new_event:
        persona.set_mood(new_event[1])

    mood = persona.next_turn(sad, in_story, life.current_activity())
    away = "busy" in mood.lower() or "Reply in at most 6 words" in mood

    extra = mood + "\n" + story_hint
    if not sad:
        extra += "\n" + life.hint()
    words = set(re.findall(r"\w+", user_message.lower()))

    if words and words <= GREETINGS and not (in_story or away or sad):
        return finish(persona.greeting_reply(), False, False)

    if not (sad or in_story or away or performing) and random.random() < SONG_CHANCE:
        extra += "\n" + SONG_HINT

    if not sad and not in_story and words & ATTACK_WORDS:
        extra += "\n" + ATTACK_HINT
    if not sad:
        extra += "\n" + SAVAGE_HINT

    if performing and not sad and not in_story and not away:
        whim_text, whim_performs = persona.performance_whim()
        extra += "\n" + whim_text
    else:
        whim_performs = True

    broke_song = False
    if sad or in_story or away or performing:
        persona.reset_break()
    else:
        broke = persona.maybe_break()
        if broke:
            kind, text, starts_story = broke
            if starts_story:
                extra += "\n" + story.start()
                in_story = True
            else:
                extra += "\n" + text
                broke_song = kind == "song"

    mood_changed = persona.take_mood_change()
    if mood_changed and not (sad or in_story or away or performing or broke_song) and random.random() < MOOD_SONG_CHANCE:
        extra += (
            "\nYOUR MOOD JUST CHANGED, and you feel like singing about it. Say in one short line that your mood changed, "
            "then sing 2 short lines of your OWN made-up funny song about " + persona.MOOD_SONG_THEME[mood_changed] + ", then add [ACTION: sing]."
        )
        broke_song = True

    quiet = in_story or away

    try:
        contents = FEWSHOT + recent_history()
        system_prompt = build_system_prompt(user_message, extra, quiet)
        raw_reply = generate(contents, system_prompt)

        # Stories, songs and his own busy life are allowed to be imaginary. Normal chat is not.
        if raw_reply and not performing and not quiet and needs_grounding_check(user_message, raw_reply) and violates_grounding(raw_reply):
            raw_reply = generate(contents, system_prompt + CORRECTION)

            if raw_reply and violates_grounding(raw_reply):
                raw_reply = random.choice(GROUNDED_FALLBACKS)
    except Exception as error:
        print(f"[brain] API error: {error}")
        history.pop()
        return FALLBACK_REPLY, None

    if not whim_performs:
        raw_reply = ACTION_PATTERN.sub("", raw_reply)

    return finish(raw_reply, (performing and whim_performs) or broke_song, in_story)


def finish(raw_reply, performing=False, in_story=False):
    text, action = split_action(raw_reply)
    limit = MAX_SENTENCES_PERFORMANCE if performing else MAX_SENTENCES_STORY if in_story else MAX_SENTENCES
    text = shorten(text, limit)

    if not text:
        history.pop()
        return FALLBACK_REPLY, None

    # Keep the tag in history so the model keeps using the same pattern.
    stored = f"{text} [ACTION: {action}]" if action else text
    history.append(
        types.Content(role="model", parts=[types.Part(text=stored)])
    )

    # Keep the list from growing forever.
    if len(history) > MAX_HISTORY * 2:
        del history[: len(history) - MAX_HISTORY * 2]

    return text, action


def get_unprompted():
    """Genman says something on his own because the user has been silent."""
    new_event = life.tick()
    if new_event:
        persona.set_mood(new_event[1])

    instruction, starts_story = persona.unprompted_task()
    event = life.latest_event()

    if event and not starts_story and random.random() < 0.4:
        instruction = f"Tell the user in 2 short lines what happened in your day: {event} Tease them if you can."

    task = story.start() if starts_story else instruction
    extra = persona.mood_hint() + "\n" + life.hint() + "\nTHE USER HAS BEEN SILENT FOR A WHILE. Say something on your own, do not ask what they want.\n" + task

    history.append(
        types.Content(role="user", parts=[types.Part(text="(the user is silent)")])
    )

    try:
        raw_reply = generate(FEWSHOT + recent_history(), build_system_prompt("", extra, True))
    except Exception as error:
        print(f"[brain] API error: {error}")
        history.pop()
        return None, None

    return finish(raw_reply, False, True)
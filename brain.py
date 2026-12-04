
from google import genai

from config import GEMINI_API_KEY
from personality import PERSONALITY
from memory import get_memories
from meme_search import search_memes
memories = get_memories()

memory_context = "\n".join(memories)

system_prompt = PERSONALITY + f"""

MEMORIES ABOUT THE USER:
{memory_context}

Use these memories naturally when relevant.
Don't repeat them unnecessarily.
Don't invent memories that aren't stored.
"""
client = genai.Client(api_key=GEMINI_API_KEY)

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config={
        "system_instruction":system_prompt,
    }
)

def get_response(user_message):

    memes = search_memes(user_message)

    if memes:
        meme_context = "\n".join(
            [
                f"Name: {meme['name']}\n"
                f"Meaning: {meme['meaning']}\n"
                f"Usage: {meme['usage']}"
                for meme in memes[:3]
            ]
        )

        prompt = f"""
Relevant meme knowledge:
{meme_context}

User message:
{user_message}

Use the meme knowledge naturally if relevant.
Don't force meme references into your reply.
"""
    else:
        prompt = user_message

    response = chat.send_message(prompt)

    return response.text
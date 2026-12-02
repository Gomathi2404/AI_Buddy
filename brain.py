
from google import genai

from config import GEMINI_API_KEY
from personality import PERSONALITY

client = genai.Client(api_key=GEMINI_API_KEY)

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config={
        "system_instruction": PERSONALITY
    }
)

def get_response(user_message):
    response = chat.send_message(user_message)
    return response.text


import asyncio
import edge_tts
import pygame


VOICE = "ta-IN-PallaviNeural"


async def generate_voice(text):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save("buddy_voice.mp3")


def speak(text):
    asyncio.run(generate_voice(text))

    pygame.mixer.init()
    pygame.mixer.music.load("buddy_voice.mp3")
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

    pygame.mixer.quit()

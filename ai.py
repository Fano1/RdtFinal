# ai.py
import os
import asyncio
from dotenv import load_dotenv
import pythoncom
import pyttsx3
from google import genai
from google.genai import types

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
gen_client = genai.Client(api_key=GOOGLE_API_KEY)

sysPrompt = (
    "You are a script writer that can take a reddit post and convert into a interesting story. "
    "Return just a story for pyttsx3 narration."
)

MAX_WORDS = 500

def review_story_gemini(text: str) -> str:
    response = gen_client.models.generate_content(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(system_instruction=sysPrompt),
        contents=text
    )
    return response.text

def split_text(text: str, max_words: int = MAX_WORDS):
    words = text.split()
    if not words:
        return []
    return [" ".join(words[i:i + max_words]) for i in range(0, len(words), max_words)]

import asyncio
import edge_tts

def synthesize_speech(text: str, output_file: str, 
                      voice: str = "en-US-AriaNeural", 
                      rate: str = "+25%", 
                      pitch: str = "+0Hz"):
    """
    Generate TTS audio using Microsoft Edge neural voices.
    """
    ssml = text

    async def run():
        # Remove ssml=True
        communicate = edge_tts.Communicate(text=ssml, voice=voice, pitch=pitch, rate=rate)
        await communicate.save(output_file)

    asyncio.run(run())
    print(f"[TTS] Saved: {output_file}")


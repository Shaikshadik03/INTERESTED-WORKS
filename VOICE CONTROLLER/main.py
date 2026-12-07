"""
Jarvis-style Voice Assistant — Groq edition (free tier)
Runs locally on YOUR computer. Push-to-talk voice control + screen awareness
+ basic PC actions, powered by Groq's vision API.

SAFETY NOTE: This assistant can move your mouse, type text, and open apps.
It asks for confirmation before any click/type/keypress action unless you
turn CONFIRM_ACTIONS off below. Keep it ON until you trust it.
"""

import os
import base64
import io
import json
import subprocess

from groq import Groq
import pyautogui
import pyttsx3
import speech_recognition as sr
from PIL import Image
import mss

# ---------- CONFIG ----------
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL = "llama-3.2-11b-vision-preview"  # Groq's official vision model
CONFIRM_ACTIONS = True                 # ask before clicking/typing — keep True while testing
# -----------------------------

client = Groq(api_key=GROQ_API_KEY)
recognizer = sr.Recognizer()
tts_engine = pyttsx3.init()


def speak(text: str):
    print(f"Jarvis: {text}")
    tts_engine.say(text)
    tts_engine.runAndWait()


def listen() -> str:
    with sr.Microphone() as source:
        print("Listening... (speak now)")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source, timeout=8, phrase_time_limit=12)
    try:
        text = recognizer.recognize_google(audio)
        print(f"You said: {text}")
        return text
    except sr.UnknownValueError:
        speak("I didn't catch that, try again.")
        return ""
    except sr.RequestError as e:
        speak("Speech recognition service failed.")
        print(e)
        return ""


def take_screenshot_b64() -> str:
    with mss.mss() as sct:
        monitor = sct.monitors[1]  # primary monitor
        shot = sct.grab(monitor)
        img = Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
        img.thumbnail((1280, 800))  # keep the payload small
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=70)
        return base64.b64encode(buf.getvalue()).decode("utf-8")


SYSTEM_PROMPT = """You are Jarvis, a voice-controlled desktop assistant.
You will be given a screenshot of the user's current screen and a spoken command (as text).

Respond ONLY with a JSON object, no other text, matching this schema:
{
  "reply": "short spoken reply to the user",
  "action": {
    "type": "none | open_app | type_text | press_key | click | move_mouse",
    "app_name": "string, only for open_app (e.g. 'notepad', 'chrome')",
    "text": "string, only for type_text",
    "key": "string, only for press_key (e.g. 'enter', 'ctrl+s')",
    "x": 0, "y": 0
  }
}

Rules:
- If the user just asked a question (no action needed), set action.type to "none".
- Only use click/move_mouse coordinates you can actually see something at in the screenshot.
- Keep "reply" short and conversational, like a real assistant would speak it aloud.
- Never invent an app name you're not confident exists.
- If you are not confident about a click target, say so in "reply" instead of guessing.
- Output ONLY the JSON object. No markdown fences, no extra commentary.
"""


def ask_jarvis(command: str, screenshot_b64: str) -> dict:
    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=500,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"Command: {command}"},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{screenshot_b64}"},
                    },
                ],
            },
        ],
    )
    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        print("Raw response that failed to parse:", raw)
        return {"reply": "I got confused parsing that, try rephrasing.", "action": {"type": "none"}}


def execute_action(action: dict):
    a_type = action.get("type", "none")
    if a_type == "none":
        return

    if CONFIRM_ACTIONS:
        speak(f"Should I {a_type.replace('_', ' ')}? Say yes to confirm.")
        confirm = listen().lower()
        if "yes" not in confirm:
            speak("Okay, cancelled.")
            return

    try:
        if a_type == "open_app":
            subprocess.Popen(action.get("app_name", ""), shell=True)
        elif a_type == "type_text":
            pyautogui.write(action.get("text", ""), interval=0.03)
        elif a_type == "press_key":
            pyautogui.hotkey(*action.get("key", "").split("+"))
        elif a_type == "click":
            pyautogui.click(action.get("x", 0), action.get("y", 0))
        elif a_type == "move_mouse":
            pyautogui.moveTo(action.get("x", 0), action.get("y", 0), duration=0.3)
    except Exception as e:
        speak("That action failed.")
        print(e)


def main():
    speak("Jarvis online. Press Enter and speak your command.")
    while True:
        cmd = input("\nPress ENTER to talk to Jarvis, or type 'quit' to exit.\n> ")
        if cmd.strip().lower() == "quit":
            speak("Goodbye.")
            break

        heard = listen()
        if not heard:
            continue

        screenshot_b64 = take_screenshot_b64()
        result = ask_jarvis(heard, screenshot_b64)

        speak(result.get("reply", "Done."))
        execute_action(result.get("action", {"type": "none"}))


if __name__ == "__main__":
    main()
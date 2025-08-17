# config.py
import os
import httpx
from dotenv import load_dotenv

# --- Initialization ---
load_dotenv()

# --- API Keys & Configuration ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

# --- Proxy Settings (Optional) ---
# Reads proxy settings from your environment if they exist.
http_proxy = os.getenv("HTTP_PROXY")
https_proxy = os.getenv("HTTPS_PROXY")
PROXIES = {"http://": http_proxy, "https://": https_proxy} if http_proxy and https_proxy else None

# --- HTTP Client Configuration ---
# A more robust HTTP client with longer timeouts for handling large audio uploads.
TIMEOUT = httpx.Timeout(30.0, connect=60.0)

# --- Bot Configuration ---
ELEVENLABS_VOICE_ID = "XB0fDUnXU5powFXDhCwa"
ELEVENLABS_MODEL = "eleven_multilingual_v2"
WHISPER_MODEL = "whisper-1"
LLM_MODEL = "gpt-4o"

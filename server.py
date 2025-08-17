# server.py
import os
import uvicorn
import asyncio
import uuid
import time
import jwt
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv

# Import the new bot runner and the bot manager
from bot_main import run_bot
from bot_manager import bot_manager

# --- Initialization ---
load_dotenv()
app = FastAPI()

# --- Environment Variable Validation ---
LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")
LIVEKIT_URL = os.getenv("LIVEKIT_URL")
ROOM_NAME = os.getenv("ROOM_NAME", "Voice-Bot")

if not all([LIVEKIT_API_KEY, LIVEKIT_API_SECRET, LIVEKIT_URL]):
    raise EnvironmentError("LIVEKIT_API_KEY, LIVEKIT_API_SECRET, and LIVEKIT_URL must be set.")

# --- Manual Token Generation Function ---
def create_livekit_token(identity: str, grants: dict):
    token_payload = {
        'exp': int(time.time()) + 3600,
        'iat': int(time.time()),
        'nbf': int(time.time()),
        'iss': LIVEKIT_API_KEY,
        'sub': identity,
        'video': grants,
    }
    return jwt.encode(token_payload, LIVEKIT_API_SECRET, algorithm='HS256')

# --- API Endpoints ---
@app.get("/", include_in_schema=False)
async def read_root():
    return FileResponse("static/index.html")

@app.get("/get-token")
async def get_token():
    user_identity = f"user-{uuid.uuid4()}"
    user_grants = {
        'roomJoin': True, 'room': ROOM_NAME, 'canPublish': True, 'canSubscribe': True,
    }
    user_token = create_livekit_token(user_identity, user_grants)

    bot_identity = f"bot-{uuid.uuid4()}"
    bot_grants = {
        'roomJoin': True, 'room': ROOM_NAME, 'canPublish': True, 'canSubscribe': True, 'hidden': True,
    }
    bot_token = create_livekit_token(bot_identity, bot_grants)

    # Use the bot manager to safely start the bot task in the background.
    await bot_manager.start_bot_task(run_bot(LIVEKIT_URL, bot_token))

    return {"token": user_token, "url": LIVEKIT_URL}

# Mount static files
app.mount("/", StaticFiles(directory="static"), name="static")

# --- Main Execution Block ---
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

Ola Customer Support AI Voice Bot
This project is a real-time, conversational AI voice bot that I built to simulate an Ola customer support agent. It's a full-stack application that listens to your voice, figures out what you're saying, comes up with a response using GPT-4o, and then speaks that response back to you.

The whole thing runs on a Python backend with a simple web frontend, and all the real-time voice communication is handled by LiveKit.

What it Can Do
Real-Time Conversation: You can talk to it naturally, back and forth.

Smart Interruption: If you start talking while the bot is, it'll stop immediately, just like a real person would.

Language Detection: It's smart enough to detect whether you're speaking Hindi or English, which helps make the transcription much more accurate.

"Thinking" Sound: I added a subtle audio cue so you know when it's processing your request and about to respond.

Clean Architecture: The backend is broken up into logical modules for the config, API clients, and the bot's core logic, so it's easy to build on.

Tech Stack
Backend: Python, FastAPI, Uvicorn

AI Services: OpenAI (GPT-4o for language, Whisper for transcription), ElevenLabs (Text-to-Speech)

Real-Time Communication: LiveKit

Frontend: Plain HTML, CSS, and JavaScript
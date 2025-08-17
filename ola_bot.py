# ola_bot.py
import asyncio
import os
import tempfile
from langdetect import detect
from api_clients import openai_client, elevenlabs_client
from config import WHISPER_MODEL, LLM_MODEL


class OlaBot:
    def __init__(self, audio_player):
        self.audio_player = audio_player
        self.conversation_history = []
        self.audio_buffer = bytearray()
        self.llm_task = None

    async def get_llm_response(self, transcribed_text: str):
        self.conversation_history.append({"role": "user", "content": transcribed_text})
        if len(self.conversation_history) > 10:
            self.conversation_history = self.conversation_history[-10:]

        messages = [
                       {"role": "system",
                        "content": "You are an Ola customer support agent. Respond only in Hindi, in a brief and helpful manner."},
                   ] + self.conversation_history

        try:
            # Start playing the "thinking" sound
            await self.audio_player.play_thinking_sound()

            response = await openai_client.chat.completions.create(
                model=LLM_MODEL, messages=messages, stream=False
            )
            reply = response.choices[0].message.content
            self.conversation_history.append({"role": "assistant", "content": reply})
            return reply
        except Exception as e:
            print(f"Error getting LLM response: {e}")
            return "माफ़ कीजिये, अभी मैं जवाब नहीं दे पा रहा हूँ।"
        finally:
            # Stop the "thinking" sound
            await self.audio_player.stop_thinking_sound()

    async def process_audio_stream(self, stream):
        async for frame_event in stream:
            if hasattr(frame_event, 'frame'):
                self.audio_buffer.extend(frame_event.frame.data)
                if len(self.audio_buffer) > 32000:
                    buffer_copy = self.audio_buffer
                    self.audio_buffer = bytearray()

                    with tempfile.NamedTemporaryFile(suffix=".pcm", delete=False) as tmp_file:
                        tmp_file.write(buffer_copy)
                        tmp_file_path = tmp_file.name

                    try:
                        with open(tmp_file_path, "rb") as audio_file:
                            # Detect language for better transcription
                            try:
                                detected_lang = detect(str(buffer_copy[:500]))
                                lang_code = "hi" if detected_lang == "hi" else "en"
                            except:
                                lang_code = "hi"  # Default to Hindi

                            transcription = await openai_client.audio.transcriptions.create(
                                model=WHISPER_MODEL,
                                file=audio_file,
                                language=lang_code,
                            )
                        user_text = transcription.text.strip()
                        print(f"User said ({lang_code}): {user_text}")
                        if user_text and (self.llm_task is None or self.llm_task.done()):
                            self.llm_task = asyncio.create_task(self.handle_transcription(user_text))
                    except Exception as e:
                        print(f"Error during transcription: {e}")
                    finally:
                        os.remove(tmp_file_path)

    async def handle_transcription(self, user_text: str):
        bot_reply = await self.get_llm_response(user_text)
        print(f"Bot will say: {bot_reply}")
        await self.audio_player.play_response(bot_reply)

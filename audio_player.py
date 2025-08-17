# audio_player.py
import asyncio
import livekit.rtc as rtc
from api_clients import elevenlabs_client
from config import ELEVENLABS_VOICE_ID, ELEVENLABS_MODEL


class AudioPlayer:
    def __init__(self, room: rtc.Room):
        self.room = room
        self.audio_source = None
        self.audio_track = None
        self.thinking_task = None
        self.tts_task = None

    async def _ensure_audio_track(self):
        if not self.audio_source:
            self.audio_source = rtc.AudioSource(16000, 1)
            self.audio_track = rtc.LocalAudioTrack.create_audio_track("bot-audio", self.audio_source)
            await self.room.local_participant.publish_track(self.audio_track)
            print("Bot audio track published.")

    async def play_thinking_sound(self):
        await self._ensure_audio_track()

        # A simple, looping silent frame to indicate "thinking"
        # In a real app, you would load a looping sound file here.
        async def thinking_loop():
            try:
                silent_frame = rtc.AudioFrame(
                    data=b'\x00' * 320,  # 10ms of silence
                    sample_rate=16000,
                    num_channels=1,
                    samples_per_channel=160
                )
                while True:
                    await self.audio_source.capture_frame(silent_frame)
                    await asyncio.sleep(0.01)
            except asyncio.CancelledError:
                pass

        self.thinking_task = asyncio.create_task(thinking_loop())

    async def stop_thinking_sound(self):
        if self.thinking_task:
            self.thinking_task.cancel()
            try:
                await self.thinking_task
            except asyncio.CancelledError:
                pass
            self.thinking_task = None

    async def play_response(self, text: str):
        await self._ensure_audio_track()

        async def tts_stream_task():
            try:
                audio_stream = await elevenlabs_client.generate(
                    text=text,
                    voice=ELEVENLABS_VOICE_ID,
                    model=ELEVENLABS_MODEL,
                    stream=True,
                    output_format="pcm_16000"
                )

                async for chunk in audio_stream:
                    frame = rtc.AudioFrame(
                        data=chunk,
                        sample_rate=16000,
                        num_channels=1,
                        samples_per_channel=len(chunk) // 2
                    )
                    await self.audio_source.capture_frame(frame)
                print("Finished sending bot audio response.")
            except asyncio.CancelledError:
                print("TTS task was cancelled (interrupted).")
            except Exception as e:
                print(f"Error with ElevenLabs TTS: {e}")

        self.tts_task = asyncio.create_task(tts_stream_task())
        await self.tts_task

    async def interrupt(self):
        if self.tts_task and not self.tts_task.done():
            self.tts_task.cancel()

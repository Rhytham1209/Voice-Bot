# bot_main.py
import asyncio
import livekit.rtc as rtc
from ola_bot import OlaBot
from audio_player import AudioPlayer
from api_clients import check_api_connections


async def run_bot(url: str, token: str):
    if not await check_api_connections():
        print("Aborting bot startup due to network connection issues.")
        return

    room = rtc.Room()
    audio_player = AudioPlayer(room)
    bot = OlaBot(audio_player)

    audio_track_queue = asyncio.Queue()

    async def process_track_queue():
        while True:
            try:
                track = await audio_track_queue.get()
                audio_stream = rtc.AudioStream(track)
                await bot.process_audio_stream(audio_stream)
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Error in processing queue: {e}")

    @room.on("track_subscribed")
    def on_track_subscribed(track: rtc.Track, publication: rtc.RemoteTrackPublication,
                            participant: rtc.RemoteParticipant):
        if track.kind == rtc.TrackKind.KIND_AUDIO:
            print(f"Bot subscribed to audio track from: {participant.identity}")
            main_loop = asyncio.get_running_loop()
            main_loop.call_soon_threadsafe(audio_track_queue.put_nowait, track)

    @room.on("data_received")
    async def on_data_received(data: rtc.DataPacket):
        if data.topic == "user-speaking":
            if data.data.decode() == "true":
                await audio_player.interrupt()

    try:
        print("Bot connecting to LiveKit room using official SDK...")
        processing_task = asyncio.create_task(process_track_queue())

        await room.connect(url, token)
        print("Bot connected successfully.")

        await asyncio.Event().wait()
    except asyncio.CancelledError:
        print("Bot process was cancelled.")
    except Exception as e:
        print(f"Bot process failed: {e}")
    finally:
        print("Disconnecting bot...")
        processing_task.cancel()
        await room.disconnect()
        print("Bot disconnected.")

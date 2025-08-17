import asyncio

class BotManager:
    def __init__(self):
        self.active_bots = set()

    async def start_bot_task(self, bot_coroutine):
        """Creates a task and holds a strong reference to it."""
        task = asyncio.create_task(bot_coroutine)
        self.active_bots.add(task)
        # When the task is done, we remove it from the set to prevent memory leaks.
        task.add_done_callback(self.active_bots.discard)
        print(f"Bot task started. Active bots: {len(self.active_bots)}")

# Create a single, global instance of the manager.
bot_manager = BotManager()

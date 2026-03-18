import random
import asyncio

async def human_delay(min_seconds=45, max_seconds=180):
    """Random delay between LinkedIn actions to mimic human behaviour."""
    delay = random.uniform(min_seconds, max_seconds)
    print(f"Human delay: {delay:.2f} seconds...")
    await asyncio.sleep(delay)

async def batch_delay():
    """Longer pause between batches of actions."""
    delay = random.uniform(300, 600)  # 5-10 minute break
    print(f"Batch break: {delay/60:.2f} minutes...")
    await asyncio.sleep(delay)

NIGHT_BATCH_SIZE = 20   # IST 22:00
DAY_BATCH_SIZE = 10     # IST 11:00
MAX_DAILY_CONNECTIONS = 30
MAX_DAILY_DMS = 40

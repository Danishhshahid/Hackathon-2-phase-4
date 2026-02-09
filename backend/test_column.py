import asyncio
from sqlalchemy import text
from src.database import engine

async def test_column():
    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT message_count FROM conversations LIMIT 0"))
            print("✓ Column message_count EXISTS!")
            return True
    except Exception as e:
        print(f"✗ Column message_count DOES NOT EXIST: {e}")
        return False

if __name__ == "__main__":
    exists = asyncio.run(test_column())
    exit(0 if exists else 1)


import asyncio
from sqlalchemy import inspect, text
from src.database import engine
from src.models.conversation import Conversation

async def check_columns():
    async with engine.connect() as conn:
        # We need to run sync inspector in async context
        def get_columns(connection):
            inspector = inspect(connection)
            return inspector.get_columns('conversations'), inspector.get_table_names()

        columns, tables = await conn.run_sync(get_columns)
        print(f"\nExisting Tables: {tables}")

        print("Columns in conversations table:")
        found = False
        for col in columns:
            print(f"- {col['name']} ({col['type']})")
            if col['name'] == 'message_count':
                found = True
        
        if found:
            print("\nSUCCESS: message_count column FOUND.")
        else:
            print("\nFAILURE: message_count column NOT FOUND.")

        # Check alembic version
        try:
            result = await conn.execute(text("SELECT * FROM alembic_version"))
            version = result.scalar()
            print(f"\nCurrent Alembic Version: {version}")
        except Exception as e:
            print(f"\nCould not fetch alembic version: {e}")

if __name__ == "__main__":
    asyncio.run(check_columns())

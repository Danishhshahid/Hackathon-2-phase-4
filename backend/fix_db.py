import asyncio
from sqlalchemy import text
from src.database import engine

async def fix_database():
    print("=" * 60)
    print("Starting manual database fix...")
    print("=" * 60)
    
    try:
        async with engine.begin() as conn:
            print("\n[1/3] Adding message_count column...")
            try:
                await conn.execute(text(
                    "ALTER TABLE conversations ADD COLUMN message_count INTEGER NOT NULL DEFAULT 0"
                ))
                print("✓ Successfully added message_count column")
            except Exception as e:
                if "already exists" in str(e) or "duplicate column" in str(e).lower():
                    print("⚠ Column message_count already exists, skipping")
                else:
                    raise
            
            print("\n[2/3] Adding metadata column...")
            try:
                await conn.execute(text(
                    "ALTER TABLE conversations ADD COLUMN metadata JSONB"
                ))
                print("✓ Successfully added metadata column")
            except Exception as e:
                if "already exists" in str(e) or "duplicate column" in str(e).lower():
                    print("⚠ Column metadata already exists, skipping")
                else:
                    raise
            
            print("\n[3/3] Updating alembic_version...")
            await conn.execute(text("DELETE FROM alembic_version"))
            await conn.execute(text("INSERT INTO alembic_version (version_num) VALUES ('3d342e92da01')"))
            print("✓ Successfully updated alembic_version to 3d342e92da01")
            
        print("\n" + "=" * 60)
        print("Database fix completed successfully!")
        print("=" * 60)
        print("\nPlease restart the uvicorn server to apply changes.")
        
    except Exception as e:
        print(f"\n✗ ERROR during schema update: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(fix_database())

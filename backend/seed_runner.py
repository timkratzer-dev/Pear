import os
import sys
import sqlite3
from config import DATABASE_PATH

# Add seed dir to path
SEED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'seed')


def _already_seeded():
    conn = sqlite3.connect(DATABASE_PATH)
    count = conn.execute("SELECT COUNT(*) FROM roles").fetchone()[0]
    conn.close()
    return count > 0


def run_seeds():
    if _already_seeded():
        return
    print("Seeding reference data...")
    sys.path.insert(0, SEED_DIR)
    import seed_reference
    seed_reference.run()
    print("Seed complete.")

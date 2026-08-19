"""
backend/reset_db.py

Wipes the database completely and recreates all tables empty.
Use this whenever you want a clean slate for testing — no leftover
users, courses, or IDs from previous sessions.

Run with:
    cd backend
    python reset_db.py
"""

import os
from shared.database import DB_PATH, init_db

if os.path.exists(DB_PATH):
    os.remove(DB_PATH)
    print(f"Deleted: {DB_PATH}")
else:
    print(f"No existing database found at: {DB_PATH}")

init_db()
print("Fresh database created. All tables empty. IDs will start at 1 again.")

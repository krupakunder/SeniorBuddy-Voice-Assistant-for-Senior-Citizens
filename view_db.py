import sys
import os
import json

sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
from database import get_db_connection

def view_database():
    conn = get_db_connection()
    print("=" * 60)
    print("      VOICE ASSISTANT SQLITE DATABASE VIEWER")
    print("=" * 60)

    tables = ['reminders', 'emergency_contacts', 'settings', 'command_logs']

    for table in tables:
        print(f"\n--- TABLE: {table.upper()} ---")
        rows = conn.execute(f"SELECT * FROM {table}").fetchall()
        if not rows:
            print("(No records found)")
        else:
            print(json.dumps([dict(r) for r in rows], indent=2, ensure_ascii=False))

    conn.close()

if __name__ == '__main__':
    view_database()
    input("\nPress ENTER to exit...")

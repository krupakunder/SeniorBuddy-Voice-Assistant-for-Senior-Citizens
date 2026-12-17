import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'backend', 'voice_assistant.db')

def run_sql_query(query_str):
    if not os.path.exists(DB_PATH):
        print(f"Error: Database file not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    try:
        cursor.execute(query_str)
        if query_str.strip().upper().startswith("SELECT"):
            rows = cursor.fetchall()
            if not rows:
                print("Query returned 0 rows.")
                return
            
            # Print column headers
            columns = rows[0].keys()
            header = " | ".join(f"{col:<20}" for col in columns)
            print("-" * len(header))
            print(header)
            print("-" * len(header))
            
            # Print data rows
            for row in rows:
                print(" | ".join(f"{str(row[col]):<20}" for col in columns))
            print("-" * len(header))
            print(f"Total Rows: {len(rows)}")
        else:
            conn.commit()
            print(f"Query executed successfully. Rows affected: {cursor.rowcount}")
    except Exception as e:
        print(f"SQL Error: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    print("==========================================================")
    print("       SQLite Database Inspector & Query Runner           ")
    print("==========================================================")
    print("Default Tables in Database:")
    print(" - users")
    print(" - reminders")
    print(" - emergency_contacts")
    print(" - settings")
    print(" - command_logs")
    print("==========================================================\n")

    print("[SQL] Current Records in 'users' Table:")
    run_sql_query("SELECT id, username, full_name, created_at FROM users;")
    print("\n[SQL] Current Records in 'reminders' Table:")
    run_sql_query("SELECT id, title, time, category, dosage FROM reminders;")
    print("\n[SQL] Current Records in 'emergency_contacts' Table:")
    run_sql_query("SELECT id, name, relation, phone FROM emergency_contacts;")

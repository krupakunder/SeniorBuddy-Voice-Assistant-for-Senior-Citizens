import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), 'voice_assistant.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create Reminders Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            time TEXT NOT NULL,
            category TEXT DEFAULT 'Medicine',
            dosage TEXT DEFAULT '',
            repeat_days TEXT DEFAULT 'Daily',
            is_completed INTEGER DEFAULT 0,
            date TEXT DEFAULT '',
            user_id INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Ensure 'date' column exists in reminders table for existing databases
    try:
        cursor.execute("ALTER TABLE reminders ADD COLUMN date TEXT DEFAULT ''")
    except sqlite3.OperationalError:
        pass

    import datetime
    today_str = datetime.date.today().isoformat()
    tomorrow_str = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    next_week_str = (datetime.date.today() + datetime.timedelta(days=5)).isoformat()

    # Populate any empty date values in existing database
    cursor.execute("UPDATE reminders SET date = ? WHERE date IS NULL OR date = ''", (today_str,))

    # Create Emergency Contacts Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS emergency_contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            relation TEXT NOT NULL,
            phone TEXT NOT NULL,
            is_primary INTEGER DEFAULT 0,
            user_id INTEGER DEFAULT 1
        )
    ''')

    # Create Settings Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    ''')

    # Create Command Logs Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS command_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            command_text TEXT NOT NULL,
            response_text TEXT NOT NULL,
            action_type TEXT DEFAULT 'general',
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Seed Default Demo Senior User if empty
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        demo_password_hash = generate_password_hash('pass123')
        cursor.execute(
            "INSERT INTO users (username, password_hash, full_name) VALUES (?, ?, ?)",
            ('senior', demo_password_hash, 'Grandpa John')
        )

    # Seed Default Settings if empty
    cursor.execute("SELECT COUNT(*) FROM settings")
    if cursor.fetchone()[0] == 0:
        default_settings = [
            ('theme', 'light-warm'),        # light-warm, dark-contrast, yellow-contrast
            ('fontSize', 'large'),          # normal, large, xlarge
            ('voiceSpeed', '0.9'),          # 0.7 to 1.2
            ('voicePitch', '1.0'),          # 0.8 to 1.2
            ('voiceVolume', '1.0'),         # 0.0 to 1.0
            ('voiceLanguage', 'en-US'),
            ('autoListen', 'false'),
            ('soundAlerts', 'true')
        ]
        cursor.executemany("INSERT INTO settings (key, value) VALUES (?, ?)", default_settings)

    # Seed Default Reminders if empty
    cursor.execute("SELECT COUNT(*) FROM reminders")
    if cursor.fetchone()[0] == 0:
        default_reminders = [
            ('Morning Blood Pressure Pill', '08:00', 'Medicine', '1 Tablet with warm water', 'Daily', 0, today_str),
            ('Lunch Diabetes Medicine', '13:00', 'Medicine', '1 Capsule after meal', 'Daily', 0, today_str),
            ('Dr. Smith Appointment', '15:30', 'Appointment', 'City Health Clinic - Room 204', 'Once', 0, tomorrow_str),
            ('Evening Walk in Park', '17:30', 'Activity', '30 minutes gentle walking', 'Daily', 0, today_str),
            ('Night Calcium Supplement', '21:00', 'Medicine', '1 Tablet before bed', 'Daily', 0, today_str),
            ('Cardiologist Health Checkup', '10:00', 'Appointment', 'St. Jude Heart Hospital', 'Once', 0, next_week_str)
        ]
        cursor.executemany(
            "INSERT INTO reminders (title, time, category, dosage, repeat_days, is_completed, date) VALUES (?, ?, ?, ?, ?, ?, ?)",
            default_reminders
        )

    # Seed Default Emergency Contacts if empty
    cursor.execute("SELECT COUNT(*) FROM emergency_contacts")
    if cursor.fetchone()[0] == 0:
        default_contacts = [
            ('Sarah Johnson', 'Daughter', '+1 (555) 234-5678', 1),
            ('Dr. Robert Chen', 'Primary Physician', '+1 (555) 876-5432', 0),
            ('Michael Miller', 'Son / Caregiver', '+1 (555) 345-6789', 0),
            ('Emergency Services', 'Ambulance / SOS', '911', 0)
        ]
        cursor.executemany(
            "INSERT INTO emergency_contacts (name, relation, phone, is_primary) VALUES (?, ?, ?, ?)",
            default_contacts
        )

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully.")
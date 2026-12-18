import os
import re
import sqlite3
from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db_connection, init_db
from voice_engine import CommandProcessor, MULTILINGUAL_RESPONSES

FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
CORS(app)

# Ensure database tables exist
init_db()

# --- VALIDATION HELPER FUNCTIONS ---
def validate_time_format(time_str):
    if not time_str or not isinstance(time_str, str):
        return False
    clean = time_str.strip()
    regex_24h = r'^(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?$'
    regex_12h = r'^(?:0?[1-9]|1[0-2]):[0-5]\d(?::[0-5]\d)?\s*(?:[aA][mM]|[pP][mM])?$'
    return bool(re.match(regex_24h, clean) or re.match(regex_12h, clean))

def validate_phone_format(phone_str):
    if not phone_str or not isinstance(phone_str, str):
        return False
    regex_phone = r'^\+?[\d\s\-\(\)]{3,20}$'
    return bool(re.match(regex_phone, phone_str.strip()))

# --- API ENDPOINTS WITH VALIDATION ---

@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    if os.path.exists(os.path.join(FRONTEND_DIR, path)):
        return send_from_directory(FRONTEND_DIR, path)
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        "status": "online",
        "title": "Voice Assistant for Senior Citizens",
        "validation": "active",
        "authentication": "active",
        "os": "Windows 10/11",
        "languages": ["en-US", "te-IN", "kn-IN", "ml-IN", "tcy-IN", "hi-IN", "es-ES", "fr-FR", "de-DE"],
        "database": "SQLite"
    })

@app.route('/api/auth/save-user', methods=['POST'])
def save_user_to_db():
    data = request.json or {}
    name_str = str(data.get('name', '')).strip()
    if not name_str:
        return jsonify({"error": "User name cannot be empty"}), 400
    if name_str.isdigit() or not re.search(r'[a-zA-Z]', name_str):
        return jsonify({"error": "Invalid user name! Only letters/names (strings) are allowed. Numbers/integers cannot be used for login."}), 400

    username = re.sub(r'[^a-zA-Z0-9_]', '_', name_str.lower())
    if len(username) < 2:
        username = "user_" + username

    conn = get_db_connection()
    cursor = conn.cursor()
    existing = cursor.execute("SELECT id, username, full_name, created_at FROM users WHERE LOWER(full_name) = ? OR username = ?", (name_str.lower(), username)).fetchone()
    
    if existing:
        conn.close()
        return jsonify({
            "status": "success",
            "message": "User loaded from existing SQLite record.",
            "user": dict(existing)
        }), 200
    
    pwd_hash = generate_password_hash("pass123")
    cursor.execute(
        "INSERT INTO users (username, password_hash, full_name) VALUES (?, ?, ?)",
        (username, pwd_hash, name_str)
    )
    new_id = cursor.lastrowid
    conn.commit()
    user_row = cursor.execute("SELECT id, username, full_name, created_at FROM users WHERE id = ?", (new_id,)).fetchone()
    conn.close()

    return jsonify({
        "status": "success",
        "message": "New user saved directly into SQLite users table!",
        "user": dict(user_row)
    }), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json or {}
    username = str(data.get('username', '')).strip().lower()
    password = str(data.get('password', '')).strip()

    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()

    if not user or not check_password_hash(user['password_hash'], password):
        return jsonify({"error": "Invalid username or password credentials."}), 401

    return jsonify({
        "status": "authenticated",
        "user": {
            "id": user['id'],
            "username": user['username'],
            "full_name": user['full_name']
        }
    })

@app.route('/api/reminders', methods=['GET'])
def get_reminders():
    conn = get_db_connection()
    reminders = conn.execute("SELECT * FROM reminders ORDER BY date ASC, time ASC").fetchall()
    conn.close()
    return jsonify([dict(r) for r in reminders])

@app.route('/api/reminders', methods=['POST'])
def add_reminder():
    import datetime
    data = request.json or {}
    title = str(data.get('title', '')).strip()
    time_val = str(data.get('time', '')).strip()
    category = str(data.get('category', 'Medicine')).strip()
    dosage = str(data.get('dosage', '')).strip()
    date_val = str(data.get('date', '')).strip()

    if not date_val:
        date_val = datetime.date.today().isoformat()

    if not title or len(title) < 2:
        return jsonify({"error": "Validation Error: Title must be at least 2 characters long."}), 400

    if not validate_time_format(time_val):
        return jsonify({"error": "Validation Error: Invalid time format. Must be HH:MM or HH:MM AM/PM."}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO reminders (title, time, category, dosage, date, is_completed) VALUES (?, ?, ?, ?, ?, 0)",
        (title, time_val, category, dosage, date_val)
    )
    new_id = cursor.lastrowid
    conn.commit()
    new_reminder = conn.execute("SELECT * FROM reminders WHERE id = ?", (new_id,)).fetchone()
    conn.close()

    return jsonify(dict(new_reminder)), 201

@app.route('/api/reminders/<int:reminder_id>/toggle', methods=['POST'])
def toggle_reminder(reminder_id):
    conn = get_db_connection()
    reminder = conn.execute("SELECT is_completed FROM reminders WHERE id = ?", (reminder_id,)).fetchone()
    if not reminder:
        conn.close()
        return jsonify({"error": "Reminder not found"}), 404

    new_status = 0 if reminder['is_completed'] == 1 else 1
    conn.execute("UPDATE reminders SET is_completed = ? WHERE id = ?", (new_status, reminder_id))
    conn.commit()
    conn.close()
    return jsonify({"id": reminder_id, "is_completed": new_status})

@app.route('/api/reminders/<int:reminder_id>', methods=['DELETE'])
def delete_reminder(reminder_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "id": reminder_id})

@app.route('/api/contacts', methods=['GET'])
def get_contacts():
    conn = get_db_connection()
    contacts = conn.execute("SELECT * FROM emergency_contacts ORDER BY is_primary DESC, name ASC").fetchall()
    conn.close()
    return jsonify([dict(c) for c in contacts])

@app.route('/api/contacts', methods=['POST'])
def add_contact():
    data = request.json or {}
    name = str(data.get('name', '')).strip()
    relation = str(data.get('relation', '')).strip()
    phone = str(data.get('phone', '')).strip()

    if not name or len(name) < 2:
        return jsonify({"error": "Validation Error: Contact name must be at least 2 characters long."}), 400

    if not validate_phone_format(phone):
        return jsonify({"error": "Validation Error: Invalid phone number format."}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO emergency_contacts (name, relation, phone, is_primary) VALUES (?, ?, ?, 0)",
        (name, relation, phone)
    )
    new_id = cursor.lastrowid
    conn.commit()
    new_contact = conn.execute("SELECT * FROM emergency_contacts WHERE id = ?", (new_id,)).fetchone()
    conn.close()

    return jsonify(dict(new_contact)), 201

@app.route('/api/contacts/<int:contact_id>', methods=['DELETE'])
def delete_contact(contact_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM emergency_contacts WHERE id = ?", (contact_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "id": contact_id})

@app.route('/api/settings', methods=['GET'])
def get_settings():
    conn = get_db_connection()
    rows = conn.execute("SELECT key, value FROM settings").fetchall()
    conn.close()
    return jsonify({r['key']: r['value'] for r in rows})

@app.route('/api/settings', methods=['POST'])
def update_settings():
    data = request.json or {}
    conn = get_db_connection()
    for key, val in data.items():
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(val)))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "settings": data})

@app.route('/api/voice/process', methods=['POST'])
def process_voice():
    import datetime
    data = request.json or {}
    command_text = str(data.get('command', '')).strip()
    lang = str(data.get('lang', 'en-US')).strip()

    if not command_text:
        return jsonify({"error": "Empty command provided."}), 400

    result = CommandProcessor.process_command(command_text, lang=lang)

    if result.get('action') == 'add_reminder' and result.get('data'):
        title = result['data'].get('title', 'Medicine')
        time_val = result['data'].get('time', '09:00 AM')
        category = result['data'].get('category', 'Medicine')
        dosage = result['data'].get('dosage', '')
        date_val = result['data'].get('date', datetime.date.today().isoformat())
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO reminders (title, time, category, dosage, date, is_completed) VALUES (?, ?, ?, ?, ?, 0)",
                (title, time_val, category, dosage, date_val)
            )
            result['data']['id'] = cursor.lastrowid
            conn.commit()
            conn.close()
        except Exception as e:
            print("DB Voice Save Error:", e)

    if result.get('action') == 'call_contact':
        target = result['data'].get('target', '').strip()
        conn = get_db_connection()
        if target:
            contact = conn.execute(
                "SELECT * FROM emergency_contacts WHERE LOWER(name) LIKE ? OR LOWER(relation) LIKE ? LIMIT 1",
                (f"%{target.lower()}%", f"%{target.lower()}%")
            ).fetchone()
        else:
            contact = conn.execute("SELECT * FROM emergency_contacts LIMIT 1").fetchone()
        conn.close()

        lang_dict = MULTILINGUAL_RESPONSES.get(lang, MULTILINGUAL_RESPONSES['en-US'])
        if contact:
            prefix = lang_dict.get('call_prefix', "Calling {name} at {phone} now.")
            result['speech_response'] = prefix.format(name=contact['name'], phone=contact['phone'], relation=contact['relation'])
            result['data']['contact_name'] = contact['name']
            result['data']['phone'] = contact['phone']
            result['data']['relation'] = contact['relation']
            result['data']['found'] = True
        else:
            not_found = lang_dict.get('call_not_found', "Could not find '{target}' in your saved contacts.")
            result['speech_response'] = not_found.format(target=target)
            result['data']['found'] = False

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO command_logs (command_text, response_text, action_type) VALUES (?, ?, ?)",
        (command_text, result.get('speech_response', ''), result.get('action', 'general'))
    )
    conn.commit()
    conn.close()

    return jsonify(result)

@app.route('/api/emergency/trigger', methods=['POST'])
def trigger_sos():
    conn = get_db_connection()
    contacts = [dict(c) for c in conn.execute("SELECT * FROM emergency_contacts").fetchall()]
    conn.execute(
        "INSERT INTO command_logs (command_text, response_text, action_type) VALUES (?, ?, ?)",
        ('SOS EMERGENCY BUTTON TRIGGERED', 'Broadcasted emergency alert to all contacts.', 'emergency')
    )
    conn.commit()
    conn.close()
    return jsonify({
        "status": "SOS_ACTIVATED",
        "message": "Emergency alert broadcasted to all emergency contacts.",
        "all_contacts": contacts
    })

@app.route('/api/db/all', methods=['GET'])
def get_all_db():
    conn = get_db_connection()
    data = {
        "users": [dict(u) for u in conn.execute("SELECT id, username, full_name, created_at FROM users").fetchall()],
        "reminders": [dict(r) for r in conn.execute("SELECT * FROM reminders").fetchall()],
        "emergency_contacts": [dict(c) for c in conn.execute("SELECT * FROM emergency_contacts").fetchall()],
        "settings": [dict(s) for s in conn.execute("SELECT * FROM settings").fetchall()],
        "command_logs": [dict(l) for l in conn.execute("SELECT * FROM command_logs ORDER BY id DESC LIMIT 20").fetchall()]
    }
    conn.close()
    return jsonify(data)

@app.route('/api/db/download', methods=['GET'])
def download_db():
    from database import DB_PATH
    if os.path.exists(DB_PATH):
        return send_file(DB_PATH, as_attachment=True, download_name='voice_assistant.db')
    return jsonify({"error": "Database file not found"}), 404

if __name__ == '__main__':
    print("==========================================================")
    print("      Voice Assistant for Senior Citizens - System        ")
    print("==========================================================")
    print("[1] Initializing SQLite database...")
    print("[2] Launching web browser interface...")
    print("[3] Starting Python Flask backend server on http://127.0.0.1:5000 ...")
    app.run(host='0.0.0.0', port=5000, debug=False)

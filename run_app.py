import sys
import os
import webbrowser
import threading
import time

# Add backend directory to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from database import init_db
from app import app

def open_browser():
    time.sleep(1.5)
    url = "http://127.0.0.1:5000"
    print(f"Opening Voice Assistant in web browser at: {url}")
    webbrowser.open(url)

if __name__ == '__main__':
    print("==========================================================")
    print("      Voice Assistant for Senior Citizens - System        ")
    print("==========================================================")
    print("[1] Initializing SQLite database...")
    init_db()

    print("[2] Launching web browser interface...")
    threading.Thread(target=open_browser, daemon=True).start()

    print("[3] Starting Python Flask backend server on http://127.0.0.1:5000 ...")
    app.run(host='127.0.0.1', port=5000, debug=False)

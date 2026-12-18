import unittest
import sys
import os
import json

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend')))

from app import app
from database import init_db

class TestValidation(unittest.TestCase):
    def setUp(self):
        init_db()
        self.app = app.test_client()
        self.app.testing = True

    def test_health_check(self):
        response = self.app.get('/api/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data.get('validation'), 'active')

    # REMINDER VALIDATION TESTS
    def test_valid_reminder_creation(self):
        payload = {
            "title": "Aspirin 100mg",
            "time": "08:30",
            "category": "Medicine",
            "dosage": "1 Tablet after breakfast"
        }
        response = self.app.post('/api/reminders', json=payload)
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['title'], "Aspirin 100mg")

    def test_invalid_reminder_empty_title(self):
        payload = {
            "title": "A", # Too short (< 2 chars)
            "time": "09:00",
            "category": "Medicine"
        }
        response = self.app.post('/api/reminders', json=payload)
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn("error", data)

    def test_invalid_reminder_bad_time(self):
        payload = {
            "title": "Blood Pressure Pill",
            "time": "25:99", # Invalid time
            "category": "Medicine"
        }
        response = self.app.post('/api/reminders', json=payload)
        self.assertEqual(response.status_code, 400)

    # EMERGENCY CONTACT VALIDATION TESTS
    def test_valid_contact_creation(self):
        payload = {
            "name": "Dr. Smith",
            "relation": "Physician",
            "phone": "+91 9876543210"
        }
        response = self.app.post('/api/contacts', json=payload)
        self.assertEqual(response.status_code, 201)

    def test_invalid_contact_bad_phone(self):
        payload = {
            "name": "Daughter",
            "relation": "Family",
            "phone": "abc-invalid-phone" # Invalid phone format
        }
        response = self.app.post('/api/contacts', json=payload)
        self.assertEqual(response.status_code, 400)

    # VOICE COMMAND VALIDATION TESTS
    def test_invalid_empty_voice_command(self):
        payload = {"command": "", "lang": "en-US"}
        response = self.app.post('/api/voice/process', json=payload)
        self.assertEqual(response.status_code, 400)

if __name__ == '__main__':
    unittest.main()

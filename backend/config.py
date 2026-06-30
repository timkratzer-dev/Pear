import os

BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, 'data', 'caltrack.db')
REPORTS_DIR   = os.path.join(BASE_DIR, 'data', 'reports')
SECRET_KEY    = 'change-this-in-production-pear-caltrack-2025'
SESSION_HOURS = 8

os.makedirs(REPORTS_DIR, exist_ok=True)

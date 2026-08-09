import os

# ==================================================
# BASE DIRECTORY
# ==================================================
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# ==================================================
# FOLDER CONFIGURATION
# ==================================================
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
RESULT_FOLDER = os.path.join(BASE_DIR, "results")

# ==================================================
# AUTO CREATE FOLDER
# ==================================================
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

# ==================================================
# FILE CONFIGURATION
# ==================================================
# Diubah menjadi set agar mendukung CSV dan Excel sesuai logika app.py
ALLOWED_EXTENSIONS = {"csv", "xlsx", "xls"}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

# ==================================================
# K-MEANS CONFIGURATION
# ==================================================
DEFAULT_K = 3
MAX_ITERATION = 300
RANDOM_STATE = 42

# ==================================================
# FLASK SECRET
# ==================================================
SECRET_KEY = "sistem_keamanan_laut"

# ==================================================
# MYSQL DATABASE (Disinkronkan dengan app.py)
# ==================================================
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = ""  # Kosongkan jika menggunakan XAMPP default
DB_NAME = "db_keamanan_laut"  # Pastikan nama database ini sama dengan yang ada di phpMyAdmin Anda

# ==================================================
# APP INFORMATION
# ==================================================
APP_NAME = "Sistem Analisis Keamanan Laut"
APP_VERSION = "1.0"
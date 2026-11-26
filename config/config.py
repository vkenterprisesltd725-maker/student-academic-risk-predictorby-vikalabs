import os
import sys
from pathlib import Path

# Base directories: BUNDLE_DIR holds read-only bundled assets (models, schema),
# while RUNTIME_DIR holds writable data (database, reports, logs) next to the executable.
BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
RUNTIME_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else BUNDLE_DIR

BASE_DIR = BUNDLE_DIR
DATA_DIR = RUNTIME_DIR / "data"
MODELS_DIR = BUNDLE_DIR / "models"
REPORTS_DIR = RUNTIME_DIR / "reports"
DB_DIR = RUNTIME_DIR / "database"

# Ensure directories exist
for directory in [DATA_DIR, MODELS_DIR, REPORTS_DIR, DB_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Application settings
APP_NAME = "Student Performance & Academic Risk Prediction System"
APP_VERSION = "1.0.0"

# Database
DB_PATH = DB_DIR / "student_performance.db"

# Model
MODEL_PATH = MODELS_DIR / "risk_model.joblib"

# Supported files for import
SUPPORTED_FILE_EXTENSIONS = [".csv", ".xlsx"]

# ML & Prediction thresholds
RISK_THRESHOLDS = {
    "LOW": 0.3,
    "MEDIUM": 0.7,
    "HIGH": 1.0
}

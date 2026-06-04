"""
Configuration for Tech-Hub Twilio Voice Agent.
Store your Twilio credentials here or use environment variables.
"""

import os
from dotenv import load_dotenv

# Load from .env file if it exists
load_dotenv()

# ─── TWILIO CREDENTIALS ────────────────────────────────────────────────────────
# Get these from https://www.twilio.com/console
# DO NOT commit this file to Git with real credentials

TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "your_auth_token_here")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER", "+1234567890")

# Operator phone number (where to forward calls for option 3)
OPERATOR_PHONE = os.getenv("OPERATOR_PHONE", "+919876543210")

# ─── SERVER SETTINGS ──────────────────────────────────────────────────────────

FLASK_HOST = os.getenv("FLASK_HOST", "0.0.0.0")
FLASK_PORT = int(os.getenv("FLASK_PORT", 5000))
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"

# ─── DATABASE PATHS ───────────────────────────────────────────────────────────

DATA_DIR = os.getenv("DATA_DIR", "data")
REPAIR_DATABASE = os.path.join(DATA_DIR, "repairs.json")
BOOKINGS_DATABASE = os.path.join(DATA_DIR, "bookings.db")
CALLS_LOG = os.path.join(DATA_DIR, "calls.log")

# ─── VOICE SETTINGS ───────────────────────────────────────────────────────────

# Twilio voice options: "alice", "man", "woman"
VOICE_NAME = os.getenv("VOICE_NAME", "alice")

# Call timeout (seconds) before considering it abandoned
CALL_TIMEOUT = int(os.getenv("CALL_TIMEOUT", 30))

# DTMF timeout (seconds) to wait for digit input
DTMF_TIMEOUT = int(os.getenv("DTMF_TIMEOUT", 5))

# ─── LOGGING ──────────────────────────────────────────────────────────────────

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# ─── HELPER FUNCTION ──────────────────────────────────────────────────────────

def validate_config():
    """
    Validate that all required credentials are set.
    Raises ValueError if anything is missing.
    """
    required = [
        ("TWILIO_ACCOUNT_SID", TWILIO_ACCOUNT_SID),
        ("TWILIO_AUTH_TOKEN", TWILIO_AUTH_TOKEN),
        ("TWILIO_PHONE_NUMBER", TWILIO_PHONE_NUMBER),
    ]
    
    missing = []
    for name, value in required:
        if not value or value.startswith("your_") or value.startswith("xx"):
            missing.append(name)
    
    if missing:
        raise ValueError(
            f"Missing Twilio credentials: {', '.join(missing)}. "
            f"Set them as environment variables or edit config.py"
        )
    
    print("✓ All credentials validated.")


if __name__ == "__main__":
    # Test config on import
    validate_config()

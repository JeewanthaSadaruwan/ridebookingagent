"""Constants and configuration for the vehicle dispatch agent."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Session ID for AWS Strands tracing
SESSION_ID = "vehicle-dispatch-agent-session"

# Booking retention limits
RECENT_BOOKING_HISTORY_LIMIT = int(os.getenv("RECENT_BOOKING_HISTORY_LIMIT", "5"))
RECENT_CHAT_HISTORY_LIMIT = int(os.getenv("RECENT_CHAT_HISTORY_LIMIT", "5"))

# Database Configuration (SQLite shared in-memory by default)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "file:ride_booking?mode=memory&cache=shared"
)

# Service endpoints
BOOKING_SERVICE_URL = os.getenv("BOOKING_SERVICE_URL", "http://localhost:9001")
VEHICLE_SERVICE_URL = os.getenv("VEHICLE_SERVICE_URL", "http://localhost:9002")
SERVICE_TIMEOUT_SECONDS = float(os.getenv("SERVICE_TIMEOUT_SECONDS", "10"))

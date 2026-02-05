"""SQLite helpers for booking_service.

By default this now uses a file-backed SQLite database so data survives
restarts and can be shared across processes (backend + microservices).
"""

from __future__ import annotations

import sqlite3
import uuid
import os
from datetime import datetime
from typing import Dict, List, Optional

from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

# Use a persistent, shared database by default.
# You can override this in .env, e.g.:
#   DATABASE_URL=ride_booking.db
# or:
#   DATABASE_URL=file:ride_booking?mode=memory&cache=shared
DATABASE_URL = os.getenv("DATABASE_URL", "ride_booking.db")
_DB_IS_URI = DATABASE_URL.startswith("file:")

_CONN = sqlite3.connect(DATABASE_URL, uri=_DB_IS_URI, check_same_thread=False)
_CONN.row_factory = sqlite3.Row
_CONN.execute("PRAGMA foreign_keys = ON")

_SCHEMA_READY = False


def get_db_connection() -> sqlite3.Connection:
    return _CONN


def ensure_schema() -> None:
    global _SCHEMA_READY
    if _SCHEMA_READY:
        return
    cursor = _CONN.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS bookings (
            booking_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            vehicle_id TEXT NOT NULL,
            pickup_location TEXT NOT NULL,
            dropoff_location TEXT NOT NULL,
            pickup_time TEXT NOT NULL,
            passenger_count INTEGER NOT NULL,
            distance_km REAL,
            duration_minutes INTEGER,
            estimated_cost REAL,
            special_requirements TEXT,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            calendar_event_id TEXT
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS booking_chat_summaries (
            summary_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            booking_id TEXT NOT NULL UNIQUE,
            session_id TEXT,
            vehicle_name TEXT,
            vehicle_id TEXT,
            vehicle_type TEXT,
            pickup_location TEXT,
            dropoff_location TEXT,
            pickup_time TEXT,
            estimated_cost REAL,
            distance_km REAL,
            duration_minutes REAL,
            status TEXT,
            summary TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS dispatches (
            dispatch_id TEXT PRIMARY KEY,
            vehicle_id TEXT NOT NULL,
            trip_id TEXT,
            user_id TEXT,
            driver_name TEXT NOT NULL,
            driver_contact TEXT NOT NULL,
            dispatch_time TEXT NOT NULL,
            estimated_arrival TEXT NOT NULL,
            status TEXT NOT NULL,
            completed_at TEXT,
            pickup_location TEXT,
            dropoff_location TEXT,
            passenger_count INTEGER,
            special_requirements TEXT
        )
        """
    )
    _CONN.commit()
    _SCHEMA_READY = True


def create_booking(
    user_id: str,
    vehicle_id: str,
    pickup_location: str,
    dropoff_location: str,
    pickup_time: str,
    passenger_count: int,
    distance_km: Optional[float] = None,
    duration_minutes: Optional[int] = None,
    estimated_cost: Optional[float] = None,
    special_requirements: str = "",
    calendar_event_id: Optional[str] = None,
) -> str:
    ensure_schema()
    booking_id = str(uuid.uuid4())
    cursor = _CONN.cursor()
    cursor.execute(
        """
        INSERT INTO bookings (
            booking_id,
            user_id,
            vehicle_id,
            pickup_location,
            dropoff_location,
            pickup_time,
            passenger_count,
            distance_km,
            duration_minutes,
            estimated_cost,
            special_requirements,
            status,
            created_at,
            calendar_event_id
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            booking_id,
            user_id,
            vehicle_id,
            pickup_location,
            dropoff_location,
            pickup_time,
            passenger_count,
            distance_km,
            duration_minutes,
            estimated_cost,
            special_requirements,
            "confirmed",
            datetime.utcnow().isoformat(),
            calendar_event_id,
        ),
    )
    _CONN.commit()
    return booking_id


def get_booking_by_id(booking_id: str) -> Optional[Dict]:
    ensure_schema()
    cursor = _CONN.cursor()
    cursor.execute("SELECT * FROM bookings WHERE booking_id = ?", (booking_id,))
    row = cursor.fetchone()
    return dict(row) if row else None


def get_booking_by_calendar_event_id(event_id: str) -> Optional[Dict]:
    ensure_schema()
    cursor = _CONN.cursor()
    cursor.execute(
        "SELECT * FROM bookings WHERE calendar_event_id = ?", (event_id,)
    )
    row = cursor.fetchone()
    return dict(row) if row else None


def get_user_bookings(
    user_id: str, status: Optional[str] = None, limit: int = 10
) -> List[Dict]:
    ensure_schema()
    cursor = _CONN.cursor()
    query = "SELECT * FROM bookings WHERE user_id = ?"
    params: List[object] = [user_id]
    if status:
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)
    cursor.execute(query, params)
    return [dict(row) for row in cursor.fetchall()]


def cancel_booking(booking_id: str) -> bool:
    ensure_schema()
    cursor = _CONN.cursor()
    cursor.execute(
        "UPDATE bookings SET status = ? WHERE booking_id = ?",
        ("cancelled", booking_id),
    )
    _CONN.commit()
    return cursor.rowcount > 0


def create_dispatch(
    vehicle_id: str,
    trip_id: Optional[str],
    driver_name: str,
    driver_contact: str,
    estimated_arrival: str,
    pickup_location: str = "",
    dropoff_location: str = "",
    passenger_count: int = 1,
    special_requirements: str = "",
    user_id: Optional[str] = None,
) -> str:
    ensure_schema()
    dispatch_id = str(uuid.uuid4())
    cursor = _CONN.cursor()
    cursor.execute(
        """
        INSERT INTO dispatches (
            dispatch_id,
            vehicle_id,
            trip_id,
            user_id,
            driver_name,
            driver_contact,
            dispatch_time,
            estimated_arrival,
            status,
            completed_at,
            pickup_location,
            dropoff_location,
            passenger_count,
            special_requirements
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            dispatch_id,
            vehicle_id,
            trip_id,
            user_id,
            driver_name,
            driver_contact,
            datetime.utcnow().isoformat(),
            estimated_arrival,
            "dispatched",
            None,
            pickup_location,
            dropoff_location,
            passenger_count,
            special_requirements,
        ),
    )
    _CONN.commit()
    return dispatch_id


def save_booking_summary(
    user_id: str,
    booking_id: str,
    vehicle_id: Optional[str],
    session_id: Optional[str],
    vehicle_name: Optional[str],
    vehicle_type: Optional[str],
    pickup_location: str,
    dropoff_location: str,
    pickup_time: str,
    estimated_cost: Optional[float],
    distance_km: Optional[float],
    duration_minutes: Optional[float],
    status: str,
    summary: str,
) -> None:
    ensure_schema()
    cursor = _CONN.cursor()
    cursor.execute(
        """
        INSERT OR REPLACE INTO booking_chat_summaries (
            summary_id,
            user_id,
            booking_id,
            session_id,
            vehicle_name,
            vehicle_id,
            vehicle_type,
            pickup_location,
            dropoff_location,
            pickup_time,
            estimated_cost,
            distance_km,
            duration_minutes,
            status,
            summary,
            created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            str(uuid.uuid4()),
            user_id,
            booking_id,
            session_id,
            vehicle_name,
            vehicle_id,
            vehicle_type,
            pickup_location,
            dropoff_location,
            pickup_time,
            estimated_cost,
            distance_km,
            duration_minutes,
            status,
            summary,
            datetime.utcnow().isoformat(),
        ),
    )
    _CONN.commit()


def get_recent_booking_summaries(user_id: str, limit: int = 10) -> List[Dict]:
    ensure_schema()
    cursor = _CONN.cursor()
    cursor.execute(
        """
        SELECT * FROM booking_chat_summaries
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT ?
        """,
        (user_id, limit),
    )
    return [dict(row) for row in cursor.fetchall()]

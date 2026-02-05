"""SQLite helpers for vehicle_service.

By default this now uses a file-backed SQLite database so data survives
restarts and can be shared across processes (backend + microservices).
"""

from __future__ import annotations

import re
import sqlite3
import os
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
        CREATE TABLE IF NOT EXISTS vehicles (
            vehicle_id TEXT PRIMARY KEY,
            type TEXT NOT NULL,
            capacity INTEGER NOT NULL,
            features TEXT,
            current_location TEXT,
            status TEXT NOT NULL,
            license_plate TEXT,
            year INTEGER,
            make TEXT,
            model TEXT
        )
        """
    )
    _CONN.commit()
    _SCHEMA_READY = True


def _build_location_candidates(location: str) -> List[str]:
    base = location.strip()
    if not base:
        return []

    candidates = [base]
    lowered = re.sub(r"\s+", " ", base.lower()).strip()

    for suffix in [
        "railway station",
        "train station",
        "bus stand",
        "bus station",
        "town center",
        "city center",
        "hospital",
        "hotel",
        "airport",
        "junction",
        "station",
    ]:
        if suffix in lowered:
            trimmed = lowered.replace(suffix, "").strip(" ,")
            if trimmed:
                candidates.append(trimmed)

    if "," in base:
        first_part = base.split(",")[0].strip()
        if first_part:
            candidates.append(first_part)

    seen = set()
    unique = []
    for item in candidates:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique


def get_available_vehicles(location: str = "", vehicle_type: str = "") -> List[Dict]:
    ensure_schema()
    cursor = _CONN.cursor()

    query = "SELECT * FROM vehicles WHERE status = 'available'"
    params: List[object] = []

    if vehicle_type:
        query += " AND type = ?"
        params.append(vehicle_type)

    if location:
        candidates = _build_location_candidates(location)
        for candidate in candidates:
            cursor.execute(
                f"{query} AND lower(current_location) LIKE ?",
                params + [f"%{candidate.lower()}%"],
            )
            vehicles = [dict(row) for row in cursor.fetchall()]
            if vehicles:
                return vehicles

        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

    cursor.execute(query, params)
    return [dict(row) for row in cursor.fetchall()]


def get_vehicle_by_id(vehicle_id: str) -> Optional[Dict]:
    ensure_schema()
    cursor = _CONN.cursor()
    cursor.execute("SELECT * FROM vehicles WHERE vehicle_id = ?", (vehicle_id,))
    row = cursor.fetchone()
    return dict(row) if row else None

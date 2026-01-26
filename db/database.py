"""Database helper functions for vehicle dispatch system."""

import json
import re
import sqlite3
import threading
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from config.settings import (
    DATABASE_URL,
    RECENT_BOOKING_HISTORY_LIMIT,
    RECENT_CHAT_HISTORY_LIMIT,
)

LOG_FILE = Path(__file__).resolve().parent.parent / "logs" / "booking_agent.log"
LOG_PREFIX_RE = re.compile(r"^(?P<ts>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) - ")
USER_LOG_RE = re.compile(r"User message \(session=(?P<session>[^)]+)\): (?P<content>.*)$", re.DOTALL)
ASSISTANT_LOG_RE = re.compile(r"Agent response \(session=(?P<session>[^)]+)\): (?P<content>.*)$", re.DOTALL)

_DB_IS_URI = DATABASE_URL.startswith("file:")
_SCHEMA_LOCK = threading.Lock()
_SCHEMA_INITIALIZED = False


def _configure_connection(conn: sqlite3.Connection) -> sqlite3.Connection:
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


_KEEPER_CONN = _configure_connection(
    sqlite3.connect(DATABASE_URL, uri=_DB_IS_URI, check_same_thread=False)
)


def _iter_log_records(path: Path) -> List[str]:
    records: List[str] = []
    if not path.exists():
        return records

    buffer: List[str] = []
    with path.open("r", encoding="utf-8", errors="ignore") as handle:
        for line in handle:
            if LOG_PREFIX_RE.match(line):
                if buffer:
                    records.append("\n".join(buffer))
                buffer = [line.rstrip("\n")]
            else:
                if buffer:
                    buffer.append(line.rstrip("\n"))
        if buffer:
            records.append("\n".join(buffer))
    return records


def _clean_log_message(content: str, role: str) -> str:
    cleaned_lines: List[str] = []
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("[User:") or stripped.startswith("[MapSelection]"):
            continue
        if role == "user" and stripped.lower().startswith("user:"):
            stripped = stripped.split(":", 1)[1].strip()
        cleaned_lines.append(stripped)
    return "\n".join(cleaned_lines).strip()


def _extract_messages_from_log(session_ids: set[str]) -> Dict[str, List[Dict]]:
    if not session_ids:
        return {}

    results = {session_id: [] for session_id in session_ids}
    for record in _iter_log_records(LOG_FILE):
        prefix_match = LOG_PREFIX_RE.match(record)
        if not prefix_match:
            continue
        timestamp_raw = prefix_match.group("ts")
        try:
            timestamp = datetime.strptime(timestamp_raw, "%Y-%m-%d %H:%M:%S,%f").isoformat()
        except ValueError:
            timestamp = datetime.utcnow().isoformat()

        user_match = USER_LOG_RE.search(record)
        if user_match:
            session_id = user_match.group("session")
            if session_id in session_ids:
                content = _clean_log_message(user_match.group("content"), "user")
                if content:
                    results[session_id].append({
                        "role": "user",
                        "content": content,
                        "timestamp": timestamp,
                    })
            continue

        assistant_match = ASSISTANT_LOG_RE.search(record)
        if assistant_match:
            session_id = assistant_match.group("session")
            if session_id in session_ids:
                content = _clean_log_message(assistant_match.group("content"), "assistant")
                if content:
                    results[session_id].append({
                        "role": "assistant",
                        "content": content,
                        "timestamp": timestamp,
                    })
    return results


def _ensure_schema() -> None:
    global _SCHEMA_INITIALIZED
    if _SCHEMA_INITIALIZED:
        return
    with _SCHEMA_LOCK:
        if _SCHEMA_INITIALIZED:
            return
        from db import init_db

        init_db.init_database(reset=False)
        _SCHEMA_INITIALIZED = True


def _ensure_column(
    conn: sqlite3.Connection,
    table_name: str,
    column_name: str,
    column_type: str,
) -> None:
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = {row["name"] for row in cursor.fetchall()}
    if column_name not in columns:
        cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}")


def get_db_connection():
    """Get a connection to the SQLite database."""
    _ensure_schema()
    return _configure_connection(
        sqlite3.connect(DATABASE_URL, uri=_DB_IS_URI, check_same_thread=False)
    )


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

    # De-duplicate while preserving order
    seen = set()
    unique = []
    for item in candidates:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique


def get_available_vehicles(location: str = "", vehicle_type: str = "") -> List[Dict]:
    """
    Get list of available vehicles from database.
    
    Args:
        location: Optional location filter
        vehicle_type: Optional vehicle type filter
        
    Returns:
        List of vehicle dictionaries
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM vehicles WHERE status = 'available'"
    params = []
    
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
                cursor.close()
                conn.close()
                return vehicles

        # Fallback: no location match, return all available (with vehicle_type filter)
        cursor.execute(query, params)
        vehicles = [dict(row) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        return vehicles

    cursor.execute(query, params)
    vehicles = [dict(row) for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return vehicles


def get_vehicle_by_id(vehicle_id: str) -> Optional[Dict]:
    """Get a specific vehicle by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM vehicles WHERE vehicle_id = ?", (vehicle_id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    
    return dict(row) if row else None


def create_trip(pickup: str, dropoff: str, passengers: int, 
                requested_time: str, requirements: str = "", user_id: str = None) -> str:
    """Create a new trip in the database."""
    import uuid
    from datetime import datetime
    
    trip_id = str(uuid.uuid4())
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO trips (trip_id, user_id, pickup_location, dropoff_location, 
                          passenger_count, requested_time, special_requirements, 
                          status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?)
    """, (trip_id, user_id, pickup, dropoff, passengers, requested_time, 
          requirements, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    return trip_id


def create_dispatch(vehicle_id: str, trip_id: str, driver_name: str,
                   driver_contact: str, estimated_arrival: str,
                   pickup_location: str = "", dropoff_location: str = "",
                   passenger_count: int = 1, special_requirements: str = "",
                   user_id: str = None) -> str:
    """Create a dispatch record (trip_id is optional for dynamic bookings)."""
    import uuid
    from datetime import datetime
    
    dispatch_id = f"D-{uuid.uuid4().hex[:8]}"
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Insert dispatch with route details and user_id
    cursor.execute("""
        INSERT INTO dispatches (dispatch_id, vehicle_id, trip_id, user_id, driver_name,
                               driver_contact, dispatch_time, status, estimated_arrival)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'dispatched', ?)
    """, (dispatch_id, vehicle_id, trip_id, user_id, driver_name, driver_contact,
          datetime.now().strftime("%Y-%m-%d %H:%M:%S"), estimated_arrival))
    
    # Update vehicle status to on_trip
    cursor.execute("""
        UPDATE vehicles SET status = 'on_trip' WHERE vehicle_id = ?
    """, (vehicle_id,))
    
    # Update trip status only if trip_id exists (backward compatibility)
    if trip_id:
        cursor.execute("""
            UPDATE trips SET status = 'dispatched' WHERE trip_id = ?
        """, (trip_id,))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    return dispatch_id


def get_dispatch_by_id(dispatch_id: str) -> Optional[Dict]:
    """Get dispatch details by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT d.*, v.make, v.model, v.license_plate, t.pickup_location, t.dropoff_location
        FROM dispatches d
        LEFT JOIN vehicles v ON d.vehicle_id = v.vehicle_id
        LEFT JOIN trips t ON d.trip_id = t.trip_id
        WHERE d.dispatch_id = ?
    """, (dispatch_id,))
    
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    
    return dict(row) if row else None


def get_all_dispatches(status: str = None) -> List[Dict]:
    """Get all dispatches, optionally filtered by status."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT d.*, v.make, v.model, v.license_plate, v.type,
               t.pickup_location, t.dropoff_location, t.passenger_count
        FROM dispatches d
        LEFT JOIN vehicles v ON d.vehicle_id = v.vehicle_id
        LEFT JOIN trips t ON d.trip_id = t.trip_id
    """
    
    if status:
        query += " WHERE d.status = ?"
        cursor.execute(query, (status,))
    else:
        cursor.execute(query)
    
    dispatches = [dict(row) for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    
    return dispatches


def create_booking(user_id: str, vehicle_id: str, pickup_location: str, 
                   dropoff_location: str, pickup_time: str, passenger_count: int,
                   distance_km: float = None, duration_minutes: int = None,
                   estimated_cost: float = None, special_requirements: str = "",
                   calendar_event_id: str = None) -> str:
    """
    Create a complete booking record.
    
    Args:
        user_id: User's ID
        vehicle_id: Vehicle ID
        pickup_location: Pickup address
        dropoff_location: Dropoff address
        pickup_time: Scheduled pickup time
        passenger_count: Number of passengers
        distance_km: Trip distance
        duration_minutes: Estimated duration
        estimated_cost: Estimated cost
        special_requirements: Special requirements
        calendar_event_id: Google Calendar event ID
        
    Returns:
        Booking ID
    """
    import uuid
    from datetime import datetime
    
    booking_id = f"BK-{uuid.uuid4().hex[:8].upper()}"
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO bookings (booking_id, user_id, vehicle_id, pickup_location,
                            dropoff_location, pickup_time, passenger_count,
                            distance_km, duration_minutes, estimated_cost,
                            special_requirements, status, created_at, calendar_event_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'confirmed', ?, ?)
    """, (booking_id, user_id, vehicle_id, pickup_location, dropoff_location,
          pickup_time, passenger_count, distance_km, duration_minutes,
          estimated_cost, special_requirements, 
          datetime.now().strftime("%Y-%m-%d %H:%M:%S"), calendar_event_id))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    return booking_id


def get_user_bookings(user_id: str, status: str = None, limit: int = 10) -> List[Dict]:
    """
    Get user's booking history.
    
    Args:
        user_id: User's ID
        status: Optional status filter (confirmed, cancelled, completed)
        limit: Maximum number of bookings to return
        
    Returns:
        List of booking dictionaries
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT b.*, v.make, v.model, v.type, v.license_plate
        FROM bookings b
        LEFT JOIN vehicles v ON b.vehicle_id = v.vehicle_id
        WHERE b.user_id = ?
    """
    
    params = [user_id]
    
    if status:
        query += " AND b.status = ?"
        params.append(status)
    
    query += " ORDER BY b.created_at DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    bookings = [dict(row) for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    
    return bookings


def get_booking_by_id(booking_id: str) -> Optional[Dict]:
    """Get a specific booking by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT b.*, v.make, v.model, v.type, v.license_plate, v.features,
               u.full_name, u.email, u.phone
        FROM bookings b
        LEFT JOIN vehicles v ON b.vehicle_id = v.vehicle_id
        LEFT JOIN users u ON b.user_id = u.user_id
        WHERE b.booking_id = ?
    """, (booking_id,))
    
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    
    return dict(row) if row else None


def get_booking_by_calendar_event_id(event_id: str) -> Optional[Dict]:
    """Get a specific booking by calendar event ID."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM bookings WHERE calendar_event_id = ?
    """, (event_id,))

    row = cursor.fetchone()
    cursor.close()
    conn.close()

    return dict(row) if row else None


def cancel_booking(booking_id: str) -> bool:
    """Cancel a booking."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE bookings SET status = 'cancelled' WHERE booking_id = ?
        """, (booking_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except:
        return False


def get_user_stats(user_id: str) -> Dict:
    """Get user's booking statistics."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Total bookings
    cursor.execute("""
        SELECT COUNT(*) as total FROM bookings WHERE user_id = ?
    """, (user_id,))
    total = cursor.fetchone()['total']
    
    # Completed bookings
    cursor.execute("""
        SELECT COUNT(*) as completed FROM bookings 
        WHERE user_id = ? AND status = 'completed'
    """, (user_id,))
    completed = cursor.fetchone()['completed']
    
    # Total spent
    cursor.execute("""
        SELECT SUM(estimated_cost) as total_spent FROM bookings 
        WHERE user_id = ? AND status IN ('completed', 'confirmed')
    """, (user_id,))
    total_spent = cursor.fetchone()['total_spent'] or 0
    
    cursor.close()
    conn.close()
    
    return {
        "total_bookings": total,
        "completed_bookings": completed,
        "total_spent": round(float(total_spent), 2)
    }


def save_booking_summary(
    user_id: str,
    booking_id: str,
    vehicle_id: str | None,
    session_id: str | None,
    vehicle_name: str | None,
    vehicle_type: str | None,
    pickup_location: str,
    dropoff_location: str,
    pickup_time: str,
    estimated_cost: float | None,
    distance_km: float | None,
    duration_minutes: float | None,
    status: str,
    summary: str,
    limit: int = RECENT_BOOKING_HISTORY_LIMIT
) -> None:
    """Persist a booking-level summary while keeping only the most recent records."""
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    summary_id = f"BS-{uuid.uuid4().hex[:8].upper()}"

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO booking_chat_summaries (
            summary_id, user_id, booking_id, vehicle_id, session_id, vehicle_name, vehicle_type,
            pickup_location, dropoff_location, pickup_time, estimated_cost,
            distance_km, duration_minutes, status, summary, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT (booking_id) DO UPDATE SET
            session_id = EXCLUDED.session_id,
            vehicle_name = EXCLUDED.vehicle_name,
            vehicle_type = EXCLUDED.vehicle_type,
            pickup_location = EXCLUDED.pickup_location,
            dropoff_location = EXCLUDED.dropoff_location,
            pickup_time = EXCLUDED.pickup_time,
            estimated_cost = EXCLUDED.estimated_cost,
            distance_km = EXCLUDED.distance_km,
            duration_minutes = EXCLUDED.duration_minutes,
            status = EXCLUDED.status,
            summary = EXCLUDED.summary,
            created_at = EXCLUDED.created_at
    """, (
        summary_id,
        user_id,
        booking_id,
        vehicle_id,
        session_id,
        vehicle_name,
        vehicle_type,
        pickup_location,
        dropoff_location,
        pickup_time,
        estimated_cost,
        distance_km,
        duration_minutes,
        status,
        summary,
        now
    ))

    cursor.execute("""
        DELETE FROM booking_chat_summaries
        WHERE user_id = ? AND summary_id NOT IN (
            SELECT summary_id FROM booking_chat_summaries
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        )
    """, (user_id, user_id, limit))

    conn.commit()
    cursor.close()
    conn.close()


def get_recent_booking_summaries(user_id: str, limit: int = RECENT_BOOKING_HISTORY_LIMIT) -> List[Dict]:
    """Return the most recent booking summaries for a user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT summary_id, booking_id, session_id, vehicle_name, vehicle_type,
               pickup_location, dropoff_location, pickup_time, estimated_cost,
               distance_km, duration_minutes, status, summary, created_at
        FROM booking_chat_summaries
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT ?
    """, (user_id, limit))
    summaries = [dict(row) for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return summaries


def save_chat_history(
    user_id: str,
    session_id: str,
    summary: str,
    last_message: str | None = None,
    messages: List[Dict] | None = None,
    limit: int = RECENT_CHAT_HISTORY_LIMIT,
) -> None:
    """Persist recent chat sessions while keeping only the newest records."""
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    history_id = f"CH-{uuid.uuid4().hex[:8].upper()}"

    conn = get_db_connection()
    cursor = conn.cursor()
    _ensure_column(conn, "chat_history", "messages", "TEXT")
    messages_json = json.dumps(messages or [])
    cursor.execute("""
        INSERT INTO chat_history (
            history_id, user_id, session_id, summary, last_message, messages, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT (session_id) DO UPDATE SET
            summary = EXCLUDED.summary,
            last_message = EXCLUDED.last_message,
            messages = EXCLUDED.messages,
            created_at = EXCLUDED.created_at
    """, (history_id, user_id, session_id, summary, last_message, messages_json, now))

    cursor.execute("""
        DELETE FROM chat_history
        WHERE user_id = ? AND history_id NOT IN (
            SELECT history_id FROM chat_history
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        )
    """, (user_id, user_id, limit))

    conn.commit()
    cursor.close()
    conn.close()


def get_recent_chat_history(user_id: str, limit: int = RECENT_CHAT_HISTORY_LIMIT) -> List[Dict]:
    """Return recent chat sessions for display."""
    conn = get_db_connection()
    cursor = conn.cursor()
    _ensure_column(conn, "chat_history", "messages", "TEXT")
    cursor.execute("""
        SELECT history_id, session_id, summary, last_message, messages, created_at
        FROM chat_history
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT ?
    """, (user_id, limit))
    history = []
    for row in cursor.fetchall():
        messages_json = row["messages"]
        parsed_messages = []
        if messages_json:
            try:
                parsed_messages = json.loads(messages_json)
            except (json.JSONDecodeError, TypeError):
                parsed_messages = []
        entry = dict(row)
        entry["messages"] = parsed_messages
        history.append(entry)
    cursor.close()
    conn.close()
    missing_sessions = [entry for entry in history if not entry.get("messages")]
    if missing_sessions:
        session_ids = {entry["session_id"] for entry in missing_sessions if entry.get("session_id")}
        log_messages = _extract_messages_from_log(session_ids)
        if log_messages:
            conn = get_db_connection()
            cursor = conn.cursor()
            for entry in history:
                if entry.get("messages"):
                    continue
                session_id = entry.get("session_id")
                messages = log_messages.get(session_id) if session_id else None
                if not messages:
                    continue
                entry["messages"] = messages
                last_message = messages[-1]["content"][:160] if messages else None
                cursor.execute(
                    "UPDATE chat_history SET messages = ?, last_message = ? WHERE session_id = ?",
                    (json.dumps(messages), last_message, session_id),
                )
            conn.commit()
            cursor.close()
            conn.close()
    return history

"""Initialize in-memory DB for booking_service."""

import uuid
from datetime import datetime

from .database import ensure_schema, get_db_connection


def init_database() -> None:
    ensure_schema()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM bookings")
    booking_count = cursor.fetchone()[0]
    if booking_count == 0:
        demo_booking_id = str(uuid.uuid4())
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
                demo_booking_id,
                "demo_user",
                "vehicle_demo",
                "Colombo Fort",
                "Galle",
                datetime.utcnow().isoformat(),
                2,
                120.5,
                150,
                8500.0,
                "",
                "confirmed",
                datetime.utcnow().isoformat(),
                None,
            ),
        )
        cursor.execute(
            """
            INSERT INTO booking_chat_summaries (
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
                "demo_user",
                demo_booking_id,
                None,
                "Demo Sedan",
                "vehicle_demo",
                "Economy",
                "Colombo Fort",
                "Galle",
                datetime.utcnow().isoformat(),
                8500.0,
                120.5,
                150,
                "confirmed",
                "Demo booking from Colombo Fort to Galle",
                datetime.utcnow().isoformat(),
            ),
        )

    conn.commit()

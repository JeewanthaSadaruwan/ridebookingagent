"""Booking service to keep tools decoupled from database access."""

from typing import Dict, List, Optional

from db.database import (
    get_user_bookings as get_user_bookings_db,
    get_booking_by_id as get_booking_by_id_db,
    get_booking_by_calendar_event_id as get_booking_by_calendar_event_id_db,
    cancel_booking as cancel_booking_db,
    create_booking as create_booking_db,
    save_booking_summary as save_booking_summary_db,
    create_dispatch as create_dispatch_db,
)


def get_user_bookings(user_id: str, limit: int = 10) -> List[Dict]:
    """Return bookings for a user."""
    return get_user_bookings_db(user_id, limit=limit)


def get_booking_by_id(booking_id: str) -> Optional[Dict]:
    """Return a booking by booking ID."""
    return get_booking_by_id_db(booking_id)


def get_booking_by_calendar_event_id(event_id: str) -> Optional[Dict]:
    """Return a booking by calendar event ID."""
    return get_booking_by_calendar_event_id_db(event_id)


def cancel_booking(booking_id: str) -> bool:
    """Cancel a booking by booking ID."""
    return cancel_booking_db(booking_id)


def create_booking(
    user_id: str,
    vehicle_id: str,
    pickup_location: str,
    dropoff_location: str,
    pickup_time: str,
    passenger_count: int,
    distance_km: float | None = None,
    duration_minutes: int | None = None,
    estimated_cost: float | None = None,
    special_requirements: str = "",
    calendar_event_id: str | None = None,
) -> str:
    """Create a booking record and return the booking ID."""
    return create_booking_db(
        user_id=user_id,
        vehicle_id=vehicle_id,
        pickup_location=pickup_location,
        dropoff_location=dropoff_location,
        pickup_time=pickup_time,
        passenger_count=passenger_count,
        distance_km=distance_km,
        duration_minutes=duration_minutes,
        estimated_cost=estimated_cost,
        special_requirements=special_requirements,
        calendar_event_id=calendar_event_id,
    )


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
) -> None:
    """Persist a booking summary for quick retrieval."""
    save_booking_summary_db(
        user_id=user_id,
        booking_id=booking_id,
        vehicle_id=vehicle_id,
        session_id=session_id,
        vehicle_name=vehicle_name,
        vehicle_type=vehicle_type,
        pickup_location=pickup_location,
        dropoff_location=dropoff_location,
        pickup_time=pickup_time,
        estimated_cost=estimated_cost,
        distance_km=distance_km,
        duration_minutes=duration_minutes,
        status=status,
        summary=summary,
    )


def create_dispatch(
    vehicle_id: str,
    trip_id: str | None,
    driver_name: str,
    driver_contact: str,
    estimated_arrival: str,
    pickup_location: str = "",
    dropoff_location: str = "",
    passenger_count: int = 1,
    special_requirements: str = "",
    user_id: str | None = None,
) -> str:
    """Create a dispatch record."""
    return create_dispatch_db(
        vehicle_id=vehicle_id,
        trip_id=trip_id,
        driver_name=driver_name,
        driver_contact=driver_contact,
        estimated_arrival=estimated_arrival,
        pickup_location=pickup_location,
        dropoff_location=dropoff_location,
        passenger_count=passenger_count,
        special_requirements=special_requirements,
        user_id=user_id,
    )

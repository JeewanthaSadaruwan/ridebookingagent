"""Booking service client for external microservice calls."""

from typing import Dict, List, Optional

import requests

from config.settings import (
    BOOKING_SERVICE_URL,
    MICROSERVICE_API_KEY,
    MICROSERVICE_API_KEY_HEADER,
    MICROSERVICE_BEARER_TOKEN,
    SERVICE_TIMEOUT_SECONDS,
)


def _booking_url(path: str) -> str:
    return f"{BOOKING_SERVICE_URL.rstrip('/')}{path}"


def _microservice_headers() -> Dict[str, str]:
    """Build auth headers for deployed microservice gateways when configured."""
    headers: Dict[str, str] = {}
    if MICROSERVICE_BEARER_TOKEN:
        headers["Authorization"] = f"Bearer {MICROSERVICE_BEARER_TOKEN}"
    if MICROSERVICE_API_KEY and MICROSERVICE_API_KEY_HEADER:
        headers[MICROSERVICE_API_KEY_HEADER] = MICROSERVICE_API_KEY
    return headers


def get_user_bookings(user_id: str, limit: int = 10) -> List[Dict]:
    """Return bookings for a user."""
    response = requests.get(
        _booking_url(f"/bookings/user/{user_id}"),
        params={"limit": limit},
        headers=_microservice_headers(),
        timeout=SERVICE_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json().get("data", [])


def get_recent_booking_summaries(user_id: str, limit: int = 10) -> List[Dict]:
    """Return recent booking summaries for a user."""
    response = requests.get(
        _booking_url(f"/booking_summaries/user/{user_id}"),
        params={"limit": limit},
        headers=_microservice_headers(),
        timeout=SERVICE_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json().get("data", [])


def get_booking_by_id(booking_id: str) -> Optional[Dict]:
    """Return a booking by booking ID."""
    response = requests.get(
        _booking_url(f"/bookings/{booking_id}"),
        headers=_microservice_headers(),
        timeout=SERVICE_TIMEOUT_SECONDS,
    )
    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.json().get("data")


def get_booking_by_calendar_event_id(event_id: str) -> Optional[Dict]:
    """Return a booking by calendar event ID."""
    response = requests.get(
        _booking_url(f"/bookings/calendar/{event_id}"),
        headers=_microservice_headers(),
        timeout=SERVICE_TIMEOUT_SECONDS,
    )
    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.json().get("data")


def cancel_booking(booking_id: str) -> bool:
    """Cancel a booking by booking ID."""
    response = requests.post(
        _booking_url(f"/bookings/{booking_id}/cancel"),
        headers=_microservice_headers(),
        timeout=SERVICE_TIMEOUT_SECONDS,
    )
    if response.status_code == 404:
        return False
    response.raise_for_status()
    return bool(response.json().get("success", False))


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
    response = requests.post(
        _booking_url("/bookings"),
        headers=_microservice_headers(),
        json={
            "user_id": user_id,
            "vehicle_id": vehicle_id,
            "pickup_location": pickup_location,
            "dropoff_location": dropoff_location,
            "pickup_time": pickup_time,
            "passenger_count": passenger_count,
            "distance_km": distance_km,
            "duration_minutes": duration_minutes,
            "estimated_cost": estimated_cost,
            "special_requirements": special_requirements,
            "calendar_event_id": calendar_event_id,
        },
        timeout=SERVICE_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json().get("booking_id")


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
    response = requests.post(
        _booking_url("/booking_summaries"),
        headers=_microservice_headers(),
        json={
            "user_id": user_id,
            "booking_id": booking_id,
            "vehicle_id": vehicle_id,
            "session_id": session_id,
            "vehicle_name": vehicle_name,
            "vehicle_type": vehicle_type,
            "pickup_location": pickup_location,
            "dropoff_location": dropoff_location,
            "pickup_time": pickup_time,
            "estimated_cost": estimated_cost,
            "distance_km": distance_km,
            "duration_minutes": duration_minutes,
            "status": status,
            "summary": summary,
        },
        timeout=SERVICE_TIMEOUT_SECONDS,
    )
    response.raise_for_status()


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
    response = requests.post(
        _booking_url("/dispatches"),
        headers=_microservice_headers(),
        json={
            "vehicle_id": vehicle_id,
            "trip_id": trip_id,
            "driver_name": driver_name,
            "driver_contact": driver_contact,
            "estimated_arrival": estimated_arrival,
            "pickup_location": pickup_location,
            "dropoff_location": dropoff_location,
            "passenger_count": passenger_count,
            "special_requirements": special_requirements,
            "user_id": user_id,
        },
        timeout=SERVICE_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json().get("dispatch_id")

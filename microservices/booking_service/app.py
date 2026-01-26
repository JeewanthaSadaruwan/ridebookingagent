"""FastAPI microservice for booking operations."""

from pathlib import Path
import sys


def _find_repo_root(start: Path) -> Path:
    for candidate in [start, *start.parents]:
        if (candidate / "db").is_dir() and (candidate / "config").is_dir():
            return candidate
    return start


ROOT_DIR = _find_repo_root(Path(__file__).resolve())
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from typing import Optional, List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from db.database import (
    cancel_booking,
    create_booking,
    create_dispatch,
    get_booking_by_calendar_event_id,
    get_booking_by_id,
    get_recent_booking_summaries,
    get_user_bookings,
    save_booking_summary,
)


app = FastAPI(title="Booking Service", version="1.0.0")


class BookingCreateRequest(BaseModel):
    user_id: str
    vehicle_id: str
    pickup_location: str
    dropoff_location: str
    pickup_time: str
    passenger_count: int
    distance_km: Optional[float] = None
    duration_minutes: Optional[int] = None
    estimated_cost: Optional[float] = None
    special_requirements: str = ""
    calendar_event_id: Optional[str] = None


class DispatchCreateRequest(BaseModel):
    vehicle_id: str
    trip_id: Optional[str] = None
    driver_name: str
    driver_contact: str
    estimated_arrival: str
    pickup_location: str = ""
    dropoff_location: str = ""
    passenger_count: int = 1
    special_requirements: str = ""
    user_id: Optional[str] = None


class BookingSummaryRequest(BaseModel):
    user_id: str
    booking_id: str
    vehicle_id: Optional[str] = None
    session_id: Optional[str] = None
    vehicle_name: Optional[str] = None
    vehicle_type: Optional[str] = None
    pickup_location: str
    dropoff_location: str
    pickup_time: str
    estimated_cost: Optional[float] = None
    distance_km: Optional[float] = None
    duration_minutes: Optional[float] = None
    status: str
    summary: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/bookings/user/{user_id}")
def bookings_for_user(user_id: str, limit: int = 10, status: Optional[str] = None) -> dict:
    try:
        records = get_user_bookings(user_id=user_id, status=status, limit=limit)
        return {"data": records}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/booking_summaries/user/{user_id}")
def booking_summaries_for_user(user_id: str, limit: int = 10) -> dict:
    try:
        summaries = get_recent_booking_summaries(user_id=user_id, limit=limit)
        return {"data": summaries}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/bookings/{booking_id}")
def booking_by_id(booking_id: str) -> dict:
    record = get_booking_by_id(booking_id)
    if not record:
        raise HTTPException(status_code=404, detail="Booking not found")
    return {"data": record}


@app.get("/bookings/calendar/{event_id}")
def booking_by_calendar_event(event_id: str) -> dict:
    record = get_booking_by_calendar_event_id(event_id)
    if not record:
        raise HTTPException(status_code=404, detail="Booking not found")
    return {"data": record}


@app.post("/bookings")
def create_booking_endpoint(payload: BookingCreateRequest) -> dict:
    try:
        booking_id = create_booking(
            user_id=payload.user_id,
            vehicle_id=payload.vehicle_id,
            pickup_location=payload.pickup_location,
            dropoff_location=payload.dropoff_location,
            pickup_time=payload.pickup_time,
            passenger_count=payload.passenger_count,
            distance_km=payload.distance_km,
            duration_minutes=payload.duration_minutes,
            estimated_cost=payload.estimated_cost,
            special_requirements=payload.special_requirements,
            calendar_event_id=payload.calendar_event_id,
        )
        return {"booking_id": booking_id}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/bookings/{booking_id}/cancel")
def cancel_booking_endpoint(booking_id: str) -> dict:
    success = cancel_booking(booking_id)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to cancel booking")
    return {"success": True}


@app.post("/dispatches")
def create_dispatch_endpoint(payload: DispatchCreateRequest) -> dict:
    try:
        dispatch_id = create_dispatch(
            vehicle_id=payload.vehicle_id,
            trip_id=payload.trip_id,
            driver_name=payload.driver_name,
            driver_contact=payload.driver_contact,
            estimated_arrival=payload.estimated_arrival,
            pickup_location=payload.pickup_location,
            dropoff_location=payload.dropoff_location,
            passenger_count=payload.passenger_count,
            special_requirements=payload.special_requirements,
            user_id=payload.user_id,
        )
        return {"dispatch_id": dispatch_id}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/booking_summaries")
def save_booking_summary_endpoint(payload: BookingSummaryRequest) -> dict:
    try:
        save_booking_summary(
            user_id=payload.user_id,
            booking_id=payload.booking_id,
            vehicle_id=payload.vehicle_id,
            session_id=payload.session_id,
            vehicle_name=payload.vehicle_name,
            vehicle_type=payload.vehicle_type,
            pickup_location=payload.pickup_location,
            dropoff_location=payload.dropoff_location,
            pickup_time=payload.pickup_time,
            estimated_cost=payload.estimated_cost,
            distance_km=payload.distance_km,
            duration_minutes=payload.duration_minutes,
            status=payload.status,
            summary=payload.summary,
        )
        return {"success": True}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

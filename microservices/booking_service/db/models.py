"""Minimal data models for booking_service."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Booking:
    booking_id: str
    user_id: str
    vehicle_id: str
    pickup_location: str
    dropoff_location: str
    pickup_time: str
    passenger_count: int
    status: str
    created_at: str
    distance_km: Optional[float] = None
    duration_minutes: Optional[int] = None
    estimated_cost: Optional[float] = None
    special_requirements: str = ""
    calendar_event_id: Optional[str] = None


@dataclass
class BookingSummary:
    summary_id: str
    user_id: str
    booking_id: str
    summary: str
    created_at: str


@dataclass
class Dispatch:
    dispatch_id: str
    vehicle_id: str
    driver_name: str
    driver_contact: str
    dispatch_time: str
    estimated_arrival: str
    status: str

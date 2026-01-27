"""Minimal data models for vehicle_service."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Vehicle:
    vehicle_id: str
    type: str
    capacity: int
    status: str
    current_location: Optional[str] = None
    features: Optional[str] = None
    license_plate: Optional[str] = None
    year: Optional[int] = None
    make: Optional[str] = None
    model: Optional[str] = None

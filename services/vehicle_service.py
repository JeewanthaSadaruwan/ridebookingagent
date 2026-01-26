"""Vehicle service to abstract data access for tools and APIs."""

from typing import List, Dict, Optional

from db.database import get_available_vehicles as get_available_vehicles_db
from db.database import get_vehicle_by_id as get_vehicle_by_id_db


def list_available_vehicles(location: str = "", vehicle_type: str = "") -> List[Dict]:
    """Return vehicles available for dispatch."""
    return get_available_vehicles_db(location, vehicle_type)


def get_vehicle_by_id(vehicle_id: str) -> Optional[Dict]:
    """Return a vehicle by ID."""
    return get_vehicle_by_id_db(vehicle_id)

"""Vehicle service client for external microservice calls."""

from typing import Dict, List, Optional

import requests

from config.settings import SERVICE_TIMEOUT_SECONDS, VEHICLE_SERVICE_URL


def _vehicle_url(path: str) -> str:
    return f"{VEHICLE_SERVICE_URL.rstrip('/')}{path}"


def list_available_vehicles(location: str = "", vehicle_type: str = "") -> List[Dict]:
    """Return vehicles available for dispatch."""
    response = requests.get(
        _vehicle_url("/vehicles"),
        params={"location": location, "vehicle_type": vehicle_type},
        timeout=SERVICE_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json().get("data", [])


def get_vehicle_by_id(vehicle_id: str) -> Optional[Dict]:
    """Return a vehicle by ID."""
    response = requests.get(
        _vehicle_url(f"/vehicles/{vehicle_id}"),
        timeout=SERVICE_TIMEOUT_SECONDS,
    )
    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.json().get("data")

"""Vehicle service client for external microservice calls."""

from typing import Dict, List, Optional

import requests

from config.settings import (
    MICROSERVICE_API_KEY,
    MICROSERVICE_API_KEY_HEADER,
    MICROSERVICE_BEARER_TOKEN,
    SERVICE_TIMEOUT_SECONDS,
    VEHICLE_SERVICE_URL,
)


def _vehicle_url(path: str) -> str:
    return f"{VEHICLE_SERVICE_URL.rstrip('/')}{path}"


def _microservice_headers() -> Dict[str, str]:
    """Build auth headers for deployed microservice gateways when configured."""
    headers: Dict[str, str] = {}
    if MICROSERVICE_BEARER_TOKEN:
        headers["Authorization"] = f"Bearer {MICROSERVICE_BEARER_TOKEN}"
    if MICROSERVICE_API_KEY and MICROSERVICE_API_KEY_HEADER:
        headers[MICROSERVICE_API_KEY_HEADER] = MICROSERVICE_API_KEY
    return headers


def list_available_vehicles(location: str = "", vehicle_type: str = "") -> List[Dict]:
    """Return vehicles available for dispatch."""
    response = requests.get(
        _vehicle_url("/vehicles"),
        params={"location": location, "vehicle_type": vehicle_type},
        headers=_microservice_headers(),
        timeout=SERVICE_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json().get("data", [])


def get_vehicle_by_id(vehicle_id: str) -> Optional[Dict]:
    """Return a vehicle by ID."""
    response = requests.get(
        _vehicle_url(f"/vehicles/{vehicle_id}"),
        headers=_microservice_headers(),
        timeout=SERVICE_TIMEOUT_SECONDS,
    )
    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.json().get("data")

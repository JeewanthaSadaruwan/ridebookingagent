"""Tool for listing available vehicles in the fleet."""

from strands import tool
from services.vehicle_service import list_available_vehicles as list_available_vehicles_service


@tool
def list_available_vehicles(location: str = "", vehicle_type: str = "") -> list:
    """
    List all vehicles currently available for dispatch.
    
    Args:
        location: Optional location filter to find nearby vehicles
        vehicle_type: Optional vehicle type filter (sedan, suv, van, etc.)
        
    Returns:
        list: List of available vehicles with details
    """
    return list_available_vehicles_service(location, vehicle_type)

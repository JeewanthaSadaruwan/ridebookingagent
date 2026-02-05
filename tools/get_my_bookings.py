"""Tool to get user's booking history from database."""

from strands import tool
from services.booking_service import get_user_bookings


@tool
def get_my_bookings(user_id: str, limit: int = 10) -> dict:
    """
    Get the authenticated user's booking history from the database.
    
    Shows bookings made by the user with complete details including:
    - Booking ID
    - Vehicle information
    - Route (pickup → dropoff)
    - Pickup time
    - Passenger count
    - Distance, duration, cost
    - Booking status
    
    Args:
        user_id: User's unique ID (extract from context)
        limit: Maximum number of bookings to return (default: 10)
        
    Returns:
        dict: List of user's bookings with all details
    """
    try:
        bookings = get_user_bookings(user_id, limit=limit)
        bookings = [b for b in bookings if b.get("status") != "cancelled"]
        
        if not bookings:
            return {
                "success": True,
                "count": 0,
                "bookings": [],
                "message": "You don't have any active bookings yet."
            }
        
        # Format bookings for better presentation
        formatted_bookings = []
        for booking in bookings:
            make = booking.get("make")
            model = booking.get("model")
            vehicle_type = booking.get("type") or booking.get("vehicle_type")
            vehicle_name = booking.get("vehicle_name")
            vehicle_id = booking.get("vehicle_id")
            vehicle_label = (
                " ".join(part for part in [make, model] if part) or vehicle_name or vehicle_id or "Vehicle"
            )
            if vehicle_type and vehicle_type not in vehicle_label:
                vehicle_label = f"{vehicle_label} ({vehicle_type})"

            formatted = {
                "booking_id": booking.get("booking_id"),
                "vehicle": vehicle_label,
                "license_plate": booking.get("license_plate"),
                "route": f"{booking.get('pickup_location')} → {booking.get('dropoff_location')}",
                "pickup_location": booking.get("pickup_location"),
                "dropoff_location": booking.get("dropoff_location"),
                "pickup_time": booking.get("pickup_time"),
                "passenger_count": booking.get("passenger_count"),
                "distance_km": booking.get("distance_km"),
                "duration_minutes": booking.get("duration_minutes"),
                "estimated_cost": booking.get("estimated_cost"),
                "special_requirements": booking.get("special_requirements"),
                "status": booking.get("status"),
                "created_at": booking.get("created_at"),
            }
            formatted_bookings.append(formatted)
        
        return {
            "success": True,
            "count": len(formatted_bookings),
            "bookings": formatted_bookings,
            "message": f"Found {len(formatted_bookings)} booking(s) in your account."
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Failed to retrieve bookings: {str(e)}"
        }

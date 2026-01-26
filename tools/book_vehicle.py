"""Tool for booking a vehicle for a trip."""

from strands import tool
from services.booking_service import (
    create_dispatch,
    create_booking,
    save_booking_summary,
)
from services.vehicle_service import (
    get_vehicle_by_id,
    list_available_vehicles as list_available_vehicles_service,
)
import random
import re


def _normalize_identifier(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def _vehicle_matches(identifier: str, vehicle: dict) -> bool:
    vehicle_id = _normalize_identifier(vehicle.get("vehicle_id", ""))
    if vehicle_id and identifier == vehicle_id:
        return True

    license_plate = _normalize_identifier(vehicle.get("license_plate", ""))
    if license_plate and identifier == license_plate:
        return True

    make = vehicle.get("make") or ""
    model = vehicle.get("model") or ""
    vehicle_type = vehicle.get("type") or ""

    combined = _normalize_identifier(f"{make} {model}")
    if combined and (identifier == combined or identifier in combined or combined in identifier):
        return True

    combined_with_type = _normalize_identifier(f"{make} {model} {vehicle_type}")
    if combined_with_type and (
        identifier == combined_with_type
        or identifier in combined_with_type
        or combined_with_type in identifier
    ):
        return True

    model_norm = _normalize_identifier(model)
    if model_norm and identifier == model_norm:
        return True

    make_norm = _normalize_identifier(make)
    if make_norm and identifier == make_norm:
        return True

    type_norm = _normalize_identifier(vehicle_type)
    if type_norm and identifier == type_norm:
        return True

    return False


def _resolve_vehicle(vehicle_identifier: str):
    if not vehicle_identifier:
        return None, "Vehicle identifier is required"

    vehicle = get_vehicle_by_id(vehicle_identifier)
    if vehicle:
        return vehicle, None

    identifier = _normalize_identifier(str(vehicle_identifier))
    if not identifier:
        return None, f"Vehicle {vehicle_identifier} not found"

    matches = []
    for candidate in list_available_vehicles_service():
        if _vehicle_matches(identifier, candidate):
            matches.append(candidate)

    if len(matches) == 1:
        return matches[0], None
    if len(matches) > 1:
        match_labels = ", ".join(
            f"{v.get('vehicle_id')} ({v.get('make')} {v.get('model')})"
            for v in matches
        )
        return None, (
            f"Multiple vehicles match '{vehicle_identifier}': {match_labels}. "
            "Please specify the vehicle_id."
        )

    return None, f"Vehicle {vehicle_identifier} not found"


@tool
def book_vehicle(
    vehicle_id: str,
    pickup_location: str,
    dropoff_location: str,
    passenger_count: int = 1,
    requested_time: str = "now",
    special_requirements: str = "",
    distance_km: float = None,
    duration_minutes: int = None,
    estimated_cost: float = None,
    user_id: str = None,
    session_id: str = None
) -> dict:
    """
    Book selected vehicle for any route (anywhere to anywhere).
    
    Args:
        vehicle_id: ID of vehicle to book
        pickup_location: Pickup location (any address, coordinates, or place name)
        dropoff_location: Dropoff location (any address, coordinates, or place name)
        passenger_count: Number of passengers (default: 1)
        requested_time: Requested time (ISO format or 'now')
        special_requirements: Special requirements (wheelchair, child seat, luggage, etc.)
        distance_km: Trip distance in km
        duration_minutes: Estimated trip duration
        estimated_cost: Estimated trip cost
        user_id: User ID for personalized booking
        
    Returns:
        dict: Booking confirmation with tracking details
    """
    # Get vehicle details
    vehicle, resolve_error = _resolve_vehicle(vehicle_id)
    
    if resolve_error:
        return {
            "status": "error",
            "message": resolve_error
        }
    
    resolved_vehicle_id = vehicle['vehicle_id']

    if vehicle['status'] != 'available':
        return {
            "status": "error",
            "message": f"Vehicle {resolved_vehicle_id} is not available"
        }
    
    try:
        # Mock driver assignment
        drivers = [
            ("John Doe", "+94771234567"),
            ("Jane Smith", "+94771234568"),
            ("Mike Johnson", "+94771234569"),
            ("Sarah Williams", "+94771234570"),
            ("David Brown", "+94771234571"),
        ]
        driver_name, driver_contact = random.choice(drivers)
        
        # Estimate arrival (mock)
        estimated_arrival = f"{random.randint(5, 15)} minutes"
        
        # Create booking record if user_id is provided
        booking_id = None
        if user_id:
            try:
                booking_id = create_booking(
                    user_id=user_id,
                    vehicle_id=resolved_vehicle_id,
                    pickup_location=pickup_location,
                    dropoff_location=dropoff_location,
                    pickup_time=requested_time,
                    passenger_count=passenger_count,
                    distance_km=distance_km,
                    duration_minutes=duration_minutes,
                    estimated_cost=estimated_cost,
                    special_requirements=special_requirements
                )
                print(f"✅ Booking record created: {booking_id}")
                vehicle_make = vehicle.get("make") or ""
                vehicle_model = vehicle.get("model") or ""
                vehicle_name = " ".join(filter(None, [vehicle_make, vehicle_model])).strip() or vehicle.get("type") or "Vehicle"
                summary_text = (
                    f"{vehicle_name} from {pickup_location} to {dropoff_location} "
                    f"at {requested_time}"
                )
                try:
                    save_booking_summary(
                        user_id=user_id,
                        booking_id=booking_id,
                        vehicle_id=resolved_vehicle_id,
                        session_id=session_id,
                        vehicle_name=vehicle_name,
                        vehicle_type=vehicle.get("type"),
                        pickup_location=pickup_location,
                        dropoff_location=dropoff_location,
                        pickup_time=requested_time,
                        estimated_cost=estimated_cost,
                        distance_km=distance_km,
                        duration_minutes=duration_minutes,
                        status="confirmed",
                        summary=summary_text,
                    )
                except Exception as e:
                    print(f"⚠️ Warning: could not save booking summary: {e}")
            except Exception as e:
                print(f"⚠️ Warning: Could not create booking record: {e}")
                import traceback
                traceback.print_exc()
        else:
            print("⚠️ No user_id provided - booking will not be saved to user account")
        
        # Create dispatch in database
        dispatch_id = create_dispatch(
            vehicle_id=resolved_vehicle_id,
            trip_id=None,  # No longer required - dynamic booking
            driver_name=driver_name,
            driver_contact=driver_contact,
            estimated_arrival=estimated_arrival,
            pickup_location=pickup_location,
            dropoff_location=dropoff_location,
            passenger_count=passenger_count,
            special_requirements=special_requirements,
            user_id=user_id
        )
        
        print(f"✅ Dispatch created: {dispatch_id}")
        print(f"✅ Booking details: Vehicle {resolved_vehicle_id}, {pickup_location} → {dropoff_location}")
        
        return {
            "success": True,
            "booking_id": booking_id if booking_id else dispatch_id,
            "dispatch_id": dispatch_id,
            "vehicle_id": resolved_vehicle_id,
            "vehicle_info": f"{vehicle['year']} {vehicle['make']} {vehicle['model']}",
            "license_plate": vehicle['license_plate'],
            "status": "booked",
            "driver_name": driver_name,
            "driver_contact": driver_contact,
            "estimated_arrival": estimated_arrival,
            "route": f"{pickup_location} → {dropoff_location}",
            "pickup_location": pickup_location,
            "dropoff_location": dropoff_location,
            "passenger_count": passenger_count,
            "distance_km": distance_km,
            "duration_minutes": duration_minutes,
            "estimated_cost": estimated_cost,
            "message": f"✅ Booking confirmed! Your {vehicle['make']} {vehicle['model']} will arrive in {estimated_arrival}. Booking ID: {booking_id if booking_id else dispatch_id}"
        }
    
    except Exception as e:
        print(f"❌ ERROR in book_vehicle: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "status": "error",
            "message": f"Booking failed: {str(e)}"
        }

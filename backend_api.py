"""
FastAPI Backend for Ride Booking Agent React Frontend

This file provides REST API endpoints that the React frontend can consume.
It wraps your existing Python backend logic (agents, tools, auth, db) with HTTP endpoints.

To run:
    python backend_api.py
"""

import os

# Enable tool console mode for Strands agent (shows tool calls in terminal)
os.environ["STRANDS_TOOL_CONSOLE_MODE"] = "enabled"

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime, timedelta
import jwt
import requests

# Import your existing auth functions
from auth.auth import signup_user, login_user, get_user_by_id
from tools.geocode_location import geocode_location
from tools.calculate_route import calculate_route
from db.database import (
    save_chat_history,
    get_recent_chat_history,
    get_db_connection,
)
from services.booking_service import (
    get_booking_by_id,
    cancel_booking as cancel_booking_service,
    create_booking as create_booking_service,
    save_booking_summary,
    get_recent_booking_summaries,
    get_user_bookings,
)
from services.vehicle_service import list_available_vehicles

# Initialize FastAPI
app = FastAPI(title="Ride Booking Agent API", version="1.0.0")

# CORS configuration for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()
SECRET_KEY = "your-secret-key-change-this-in-production-2026"  # Change in production
ALGORITHM = "HS256"

# ============================================================================
# Request/Response Models
# ============================================================================

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class SignupRequest(BaseModel):
    name: str
    email: EmailStr
    phone: str
    password: str

class ChatRequest(BaseModel):
    message: str
    context: Optional[dict] = None
    sessionId: Optional[str] = None
    history: Optional[List[dict]] = None

class LocationModel(BaseModel):
    text: str
    lat: float
    lon: float

class CreateBookingRequest(BaseModel):
    pickup: LocationModel
    dropoff: LocationModel
    vehicleId: str
    scheduledTime: Optional[str] = None
    vehicleName: Optional[str] = None
    vehicleType: Optional[str] = None
    estimatedCost: Optional[float] = None
    distance: Optional[float] = None
    duration: Optional[float] = None
    sessionId: Optional[str] = None

class GeocodeRequest(BaseModel):
    location: str

class RouteRequest(BaseModel):
    pickup: LocationModel
    dropoff: LocationModel

class ReverseGeocodeRequest(BaseModel):
    lat: float
    lon: float

# ============================================================================
# Authentication Helpers
# ============================================================================

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=7)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid authentication")
        return user_id
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/")
async def root():
    return {"message": "Ride Booking Agent API", "version": "1.0.0"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

# ============================================================================
# Authentication Endpoints
# ============================================================================

@app.post("/api/auth/login")
async def login(request: LoginRequest):
    """Login with email and password"""
    try:
        print(f"Login request: email={request.email}")
        
        # Use your existing login function
        result = login_user(request.email, request.password)
        
        print(f"Login result: {result}")
        
        if not result["success"]:
            raise HTTPException(status_code=401, detail=result["message"])
        
        # Extract user data from result
        user = result["user"]
        
        # Create JWT token
        token = create_access_token({"sub": user["user_id"]})
        
        return {
            "success": True,
            "data": {
                "user": {
                    "id": user["user_id"],
                    "email": user["email"],
                    "name": user["full_name"],
                    "phone": user["phone"]
                },
                "token": token
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/auth/signup")
async def signup(request: SignupRequest):
    """Register new user"""
    try:
        print(f"Signup request: email={request.email}, name={request.name}, phone={request.phone}")
        
        # Use your existing signup function
        result = signup_user(
            email=request.email,
            password=request.password,
            full_name=request.name,
            phone=request.phone
        )
        
        print(f"Signup result: {result}")
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["message"])
        
        # Get the newly created user
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT user_id, email, full_name, phone 
            FROM users WHERE user_id = ?
        """, (result["user_id"],))
        user_data = cursor.fetchone()
        cursor.close()
        conn.close()
        
        # Create JWT token
        token = create_access_token({"sub": str(user_data[0])})
        
        return {
            "success": True,
            "data": {
                "user": {
                    "id": str(user_data[0]),
                    "email": user_data[1],
                    "name": user_data[2],
                    "phone": user_data[3]
                },
                "token": token
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/auth/profile")
async def get_profile(user_id: str = Depends(verify_token)):
    """Get current user profile"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT user_id, email, full_name, phone 
            FROM users WHERE user_id = ?
        """, (user_id,))
        user_data = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not user_data:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {
            "success": True,
            "data": {
                "id": str(user_data[0]),
                "email": user_data[1],
                "name": user_data[2],
                "phone": user_data[3]
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/auth/logout")
async def logout(user_id: str = Depends(verify_token)):
    """Logout user"""
    return {"success": True, "message": "Logged out successfully"}

# ============================================================================
# Chat Endpoints
# ============================================================================

from agents.booking_agent import BookingAgent
import asyncio

booking_agent = BookingAgent()

def _build_chat_caption(message: str, history: Optional[List[dict]]) -> str:
    text = (message or "").strip().lower()
    if not text and history:
        for entry in reversed(history):
            if entry.get("role") == "user" and entry.get("content"):
                text = entry["content"].strip().lower()
                break

    if not text:
        return "General chat"

    if any(keyword in text for keyword in ["cancel", "abort", "stop"]):
        return "Booking cancellation"
    if any(keyword in text for keyword in ["book", "ride", "pickup", "dropoff", "trip"]):
        return "New booking"
    if "my bookings" in text or "show my" in text or "list my" in text:
        return "Booking summary"
    if any(keyword in text for keyword in ["hello", "hi", "hey", "greetings"]):
        return "Greeting"
    if "thanks" in text or "thank" in text:
        return "Appreciation"

    return "General chat"


@app.post("/api/chat")
async def chat(request: ChatRequest, user_id: str = Depends(verify_token)):
    """Send message to booking agent"""
    try:
        print(f"Chat request from user {user_id}: {request.message}")
        
        # Get user details for context
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT email, full_name FROM users WHERE user_id = ?
        """, (user_id,))
        user_data = cursor.fetchone()
        cursor.close()
        conn.close()
        
        # Add user context to message so agent knows who is making the request
        user_name = user_data[1] if user_data else "User"
        user_email = user_data[0] if user_data else ""
        
        # Format message with user context that agent can extract
        message_with_context = f"[User: {user_name} ({user_email}) | user_id: {user_id}]\n\n{request.message}"
        if request.context:
            pickup = request.context.get("pickup")
            dropoff = request.context.get("dropoff")
            context_lines = []
            if pickup:
                context_lines.append(
                    f"[MapSelection] Pickup: {pickup.get('text', 'Pinned location')} "
                    f"({pickup.get('lat')}, {pickup.get('lon')})"
                )
            if dropoff:
                context_lines.append(
                    f"[MapSelection] Dropoff: {dropoff.get('text', 'Pinned location')} "
                    f"({dropoff.get('lat')}, {dropoff.get('lon')})"
                )
            if pickup and dropoff:
                try:
                    lat_diff = abs(float(pickup.get("lat")) - float(dropoff.get("lat")))
                    lon_diff = abs(float(pickup.get("lon")) - float(dropoff.get("lon")))
                    if lat_diff > 0.0005 or lon_diff > 0.0005:
                        context_lines.append(
                            "[MapSelection] Pickup and dropoff coordinates are different."
                        )
                except Exception:
                    pass
            if context_lines and "selected my" in request.message.lower():
                context_lines.append(
                    "[MapSelection] Reply should confirm locations recorded without repeating full addresses."
                )
            if context_lines:
                message_with_context = f"{message_with_context}\n\n" + "\n".join(context_lines)
        if request.history:
            history_lines = []
            for entry in request.history:
                content = (entry.get("content") or "").strip()
                if not content:
                    continue
                role_label = "User" if entry.get("role") == "user" else "Assistant"
                history_lines.append(f"{role_label}: {content}")
            if history_lines:
                history_text = "\n".join(history_lines)
                message_with_context = f"{history_text}\n\n{message_with_context}"
        
        print(f"Sending to agent with context: {message_with_context[:150]}...")
        
        # Forward the message to the booking agent
        response = await booking_agent.chat(
            message_with_context,
            session_id=request.sessionId,
            session_user_id=user_id
        )
        
        # Ensure response is a string
        if not isinstance(response, str):
            response = str(response)
        
        print(f"Sending response to frontend: {response[:100]}...")
        try:
            if request.sessionId:
                caption = _build_chat_caption(request.message, request.history)
                last_message = response.strip().split("\n")[0] if response else ""
                history_entries = list(request.history or [])
                history_entries.append({
                    "role": "assistant",
                    "content": response.strip(),
                    "timestamp": datetime.utcnow().isoformat()
                })
                save_chat_history(
                    user_id=user_id,
                    session_id=request.sessionId,
                    summary=caption,
                    last_message=last_message[:160],
                    messages=history_entries,
                )
        except Exception as e:
            print(f"Warning: could not save chat history: {e}")
        
        return {
            "success": True,
            "data": {
                "message": response.strip(),
                "needsMoreInfo": False
            }
        }
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/chat/history")
async def chat_history(user_id: str = Depends(verify_token)):
    """Return a placeholder chat history (not implemented yet)."""
    try:
        summaries = get_recent_chat_history(user_id)
        return {
            "success": True,
            "data": summaries
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ============================================================================
# Booking Endpoints
# ============================================================================

@app.get("/api/bookings/my")
async def get_my_bookings(user_id: str = Depends(verify_token)):
    """Return the saved bookings that belong to the current user."""
    try:
        records = get_user_bookings(user_id=user_id, limit=25)
        bookings = []
        for row in records:
            vehicle_id = row.get("vehicle_id") or "vehicle_unknown"
            vehicle_type = row.get("type") or "Economy"
            vehicle_name = " ".join(
                part for part in [row.get("make"), row.get("model")] if part
            ).strip() or vehicle_type

            bookings.append({
                "id": str(row.get("booking_id") or ""),
                "userId": str(row.get("user_id") or user_id),
                "pickup": {
                    "text": row.get("pickup_location") or "Pickup location",
                    "lat": 0,
                    "lon": 0,
                },
                "dropoff": {
                    "text": row.get("dropoff_location") or "Dropoff location",
                    "lat": 0,
                    "lon": 0,
                },
                "vehicle": {
                    "id": vehicle_id,
                    "type": vehicle_type,
                    "name": vehicle_name,
                    "capacity": int(row.get("passenger_count") or 4),
                    "features": ["Air Conditioning"],
                    "pricePerKm": 50,
                    "basePrice": 200,
                    "available": True,
                },
                "status": row.get("status") or "confirmed",
                "scheduledTime": row.get("pickup_time") or datetime.now().isoformat(),
                "estimatedCost": float(row.get("estimated_cost") or 0),
                "distance": float(row.get("distance_km") or 0),
                "duration": float(row.get("duration_minutes") or 0),
                "createdAt": row.get("created_at") or datetime.now().isoformat(),
                "updatedAt": row.get("created_at") or datetime.now().isoformat(),
            })

        return {
            "success": True,
            "data": bookings
        }
    except Exception as e:
        print(f"Error getting bookings: {e}")
        return {
            "success": True,
            "data": []
        }


@app.get("/api/bookings/recent")
async def get_recent_bookings(user_id: str = Depends(verify_token)):
    """Return the most recent booking summaries for the current user."""
    try:
        summaries = get_recent_booking_summaries(user_id)
        return {
            "success": True,
            "data": summaries
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/bookings")
async def create_booking(request: CreateBookingRequest, user_id: str = Depends(verify_token)):
    """Create new booking"""
    try:
        booking_id = create_booking_service(
            user_id=user_id,
            vehicle_id=request.vehicleId,
            pickup_location=request.pickup.text,
            dropoff_location=request.dropoff.text,
            pickup_time=request.scheduledTime or datetime.now().isoformat(),
            passenger_count=1,
            distance_km=request.distance,
            duration_minutes=int(request.duration) if request.duration else None,
            estimated_cost=request.estimatedCost,
            special_requirements="",
            calendar_event_id=None,
        )
        scheduled_time = request.scheduledTime or datetime.now().isoformat()
        vehicle_label = request.vehicleName or "Vehicle"
        if request.vehicleType:
            vehicle_label += f" ({request.vehicleType})"
        summary_text = (
            f"{vehicle_label} from {request.pickup.text} to {request.dropoff.text} "
            f"at {scheduled_time}"
        )

        try:
            save_booking_summary(
                user_id=user_id,
                booking_id=booking_id,
                vehicle_id=request.vehicleId,
                session_id=request.sessionId,
                vehicle_name=request.vehicleName,
                vehicle_type=request.vehicleType,
                pickup_location=request.pickup.text,
                dropoff_location=request.dropoff.text,
                pickup_time=scheduled_time,
                estimated_cost=request.estimatedCost,
                distance_km=request.distance,
                duration_minutes=request.duration,
                status="confirmed",
                summary=summary_text,
            )
        except Exception as e:
            print(f"Warning: could not persist booking summary: {e}")
        
        return {
            "success": True,
            "data": {
                "id": booking_id,
                "userId": user_id,
                "pickup": request.pickup.dict(),
                "dropoff": request.dropoff.dict(),
                "vehicle": {
                    "id": request.vehicleId,
                    "type": "Economy",
                    "name": "Toyota Prius",
                    "capacity": 4,
                    "features": ["Air Conditioning"],
                    "pricePerKm": 50,
                    "basePrice": 200,
                    "available": True
                },
                "status": "confirmed",
                "scheduledTime": request.scheduledTime or datetime.now().isoformat(),
                "estimatedCost": 5000,
                "distance": 100,
                "duration": 180,
                "driverName": "Kasun Perera",
                "driverPhone": "+94 77 123 4567",
                "createdAt": datetime.now().isoformat(),
                "updatedAt": datetime.now().isoformat()
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/bookings/{booking_id}")
async def get_booking(booking_id: str, user_id: str = Depends(verify_token)):
    """Get booking details"""
    try:
        booking = get_booking_by_id(booking_id)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")
        if str(booking.get("user_id")) != str(user_id):
            raise HTTPException(status_code=403, detail="Not authorized to view this booking")
        return {
            "success": True,
            "data": {
                "id": booking.get("booking_id") or booking_id,
                "userId": booking.get("user_id") or user_id,
                "status": booking.get("status") or "confirmed"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/bookings/{booking_id}/cancel")
async def cancel_booking(booking_id: str, user_id: str = Depends(verify_token)):
    """Cancel booking"""
    try:
        booking = get_booking_by_id(booking_id)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")
        if str(booking.get("user_id")) != str(user_id):
            raise HTTPException(status_code=403, detail="Not authorized to cancel this booking")

        if booking.get("status") == "cancelled":
            return {
                "success": True,
                "message": "Booking already cancelled"
            }

        if not cancel_booking_service(booking_id):
            raise HTTPException(status_code=400, detail="Failed to cancel booking")

        return {
            "success": True,
            "message": "Booking cancelled successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ============================================================================
# Location & Vehicle Endpoints
# ============================================================================

@app.post("/api/location/geocode")
async def geocode(request: GeocodeRequest, user_id: str = Depends(verify_token)):
    """Geocode location text to coordinates"""
    try:
        result = geocode_location(request.location)
        if not result.get("success"):
            message = result.get("message") or result.get("error") or "Failed to geocode location"
            raise HTTPException(status_code=400, detail=message)

        return {
            "success": True,
            "data": {
                "text": request.location,
                "lat": result["coordinates"]["latitude"],
                "lon": result["coordinates"]["longitude"]
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/location/route")
async def route(request: RouteRequest, user_id: str = Depends(verify_token)):
    """Calculate route between two locations"""
    try:
        result = calculate_route(
            request.pickup.lat,
            request.pickup.lon,
            request.dropoff.lat,
            request.dropoff.lon,
            request.pickup.text,
            request.dropoff.text
        )

        if not result.get("success"):
            message = result.get("message") or result.get("error") or "Failed to calculate route"
            raise HTTPException(status_code=400, detail=message)

        return {
            "success": True,
            "data": {
                "distance": result["distance_km"],
                "duration": result["duration_minutes"],
                "polyline": [
                    [request.pickup.lat, request.pickup.lon],
                    [request.dropoff.lat, request.dropoff.lon]
                ]
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/location/reverse")
async def reverse_geocode(request: ReverseGeocodeRequest, user_id: str = Depends(verify_token)):
    """Reverse geocode coordinates into a readable address"""
    try:
        url = "https://nominatim.openstreetmap.org/reverse"
        params = {
            "lat": request.lat,
            "lon": request.lon,
            "format": "json",
            "zoom": 18,
            "addressdetails": 1
        }
        headers = {
            "User-Agent": "ride-booking-agent/1.0"
        }
        response = requests.get(url, params=params, headers=headers, timeout=10)
        if response.status_code != 200:
            raise HTTPException(status_code=400, detail="Reverse geocoding failed")
        data = response.json()
        display_name = data.get("display_name")
        if not display_name:
            raise HTTPException(status_code=400, detail="No address found for location")
        return {
            "success": True,
            "data": {
                "text": display_name,
                "lat": float(request.lat),
                "lon": float(request.lon)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/vehicles")
async def get_vehicles(user_id: str = Depends(verify_token)):
    """Get available vehicles"""
    try:
        vehicles = list_available_vehicles()
        formatted = []
        for vehicle in vehicles:
            features = vehicle.get("features") or ""
            feature_list = [item.strip() for item in features.split(",") if item.strip()]
            formatted.append({
                "id": vehicle.get("vehicle_id"),
                "type": vehicle.get("type"),
                "name": " ".join(
                    part for part in [vehicle.get("make"), vehicle.get("model")] if part
                ).strip() or vehicle.get("type"),
                "capacity": int(vehicle.get("capacity") or 0),
                "features": feature_list,
                "pricePerKm": 50,
                "basePrice": 200,
                "available": vehicle.get("status") == "available",
            })
        return {
            "success": True,
            "data": formatted
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/vehicles/recommend")
async def recommend_vehicles(distance: float, user_id: str = Depends(verify_token)):
    """Get vehicle recommendations based on distance"""
    try:
        vehicles = [
            {
                "id": "vehicle_1",
                "type": "Economy",
                "name": "Toyota Prius",
                "capacity": 4,
                "features": ["Air Conditioning", "GPS"],
                "pricePerKm": 50,
                "basePrice": 200,
                "estimatedPrice": 200 + (distance * 50),
                "eta": 5,
                "available": True
            }
        ]
        
        return {
            "success": True,
            "data": vehicles
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ============================================================================
# Run the server
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    bind_host = os.getenv("BACKEND_HOST", "0.0.0.0")
    bind_port = int(os.getenv("BACKEND_PORT", "8080"))
    uvicorn.run("backend_api:app", host=bind_host, port=bind_port, reload=True)

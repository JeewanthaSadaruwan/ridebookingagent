# Ride Booking Agent

AI-powered ride booking system for Sri Lanka using natural language conversations. Built with React, FastAPI, PostgreSQL, OpenAI GPT-4o, and AWS Strands.

## Tech Stack

**Frontend:** React 18, TypeScript, Vite, TailwindCSS, React Leaflet, Zustand, TanStack Query

**Backend:** FastAPI, OpenAI GPT-4o, AWS Strands, JWT Authentication

**Database:** PostgreSQL (users, bookings, vehicles, trips, dispatches)

**External APIs:** OpenStreetMap Nominatim, OSRM, Google Calendar API

## Features

- Natural language ride booking with conversational AI
- Smart location detection and route calculation
- Real-time vehicle search (50+ vehicles)
- Dynamic pricing based on distance and time
- Interactive map interface with Leaflet
- Google Calendar integration for booking sync
- JWT-based authentication and user management

## Architecture

### High-Level Architecture

![High-Level Architecture](hl_architecture.png)

The system consists of three main layers: React frontend for user interaction, FastAPI backend with AI agent integration, and PostgreSQL database for persistent storage. External APIs handle geocoding, routing, and calendar synchronization.

## Quick Start

### Prerequisites

- Python 3.8+
- Node.js 18+
- PostgreSQL 13+
- OpenAI API key

### Installation

**1. Clone and Setup Environment**

```bash
# Create .env file
DATABASE_URL=postgresql://user:password@localhost:5432/ride_booking
OPENAI_API_KEY=your_openai_api_key
SECRET_KEY=your-secret-key-change-in-production
```

**2. Database Setup**

```bash
# Create PostgreSQL database
createdb ride_booking

# Initialize tables and load vehicle data
python -m db.init_db
```

**3. Backend Setup**

```bash
# Install dependencies
pip install -r requirements.txt

# Run backend (port 8000)
python backend_api.py
```

**4. Frontend Setup**

```bash
# Install and run frontend (port 3000)
cd frontend
npm install
npm run dev
```

**5. Optional: Google Calendar Integration**

```bash
# Setup OAuth credentials from Google Cloud Console
python google_calendar_auth.py
```

Access the application at **http://localhost:3000**

## How It Works

### Low-Level Agent Architecture

![Low-Level Architecture](ll_architecture.png)

The AI agent follows a multi-phase conversation flow:

1. **Authentication** - User logs in via JWT-based auth
2. **Natural Language Input** - User describes ride needs in plain language
3. **Location Resolution** - Agent geocodes pickup/dropoff using OpenStreetMap
4. **Route Calculation** - OSRM calculates actual driving distance and duration
5. **Vehicle Search** - Queries PostgreSQL for available vehicles
6. **Pricing Calculation** - Dynamic pricing based on vehicle type, distance, and time
7. **Recommendation** - AI suggests top 3 vehicles with reasoning
8. **Booking Confirmation** - Creates booking record and calendar event
9. **Database Storage** - Persists booking data across tables

### Agent Tools (16 Functions)

The AI agent uses these tools to handle bookings:

- **Time:** `get_current_datetime`, `calculate_future_datetime`
- **Location:** `geocode_location`, `calculate_route`
- **Vehicles:** `list_available_vehicles`, `filter_vehicles_by_constraints`, `recommend_best_vehicle`
- **Pricing:** `estimate_trip_cost`
- **Booking:** `book_vehicle`, `get_my_bookings`, `cancel_booking`
- **Calendar:** `create_calendar_booking`, `list_calendar_bookings`, `check_calendar_availability`

### API Endpoints

**Authentication**
- `POST /api/auth/signup` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/profile` - Get current user

**Chat**
- `POST /api/chat` - Send message to AI agent

**Bookings**
- `GET /api/bookings/my` - List user bookings
- `POST /api/bookings` - Create new booking
- `POST /api/bookings/{id}/cancel` - Cancel booking

**Locations**
- `POST /api/location/geocode` - Address to coordinates
- `POST /api/location/route` - Calculate route

## Project Structure

```
ridebookingagent/
├── agents/              # AI agent with Strands framework
├── auth/                # User authentication
├── config/              # Environment configuration
├── db/                  # Database operations
├── frontend/            # React TypeScript app
│   ├── src/
│   │   ├── components/  # UI components
│   │   ├── pages/       # Route pages
│   │   ├── services/    # API services
│   │   └── store/       # State management
├── models/              # OpenAI model setup
├── tools/               # 16 agent tools
├── backend_api.py       # FastAPI server
└── requirements.txt     # Python dependencies
```

## Database Schema

**users** - Authentication and profiles (user_id, email, password_hash, salt, full_name, phone)

**vehicles** - Fleet data (vehicle_id, type, capacity, features, status, make, model)

**bookings** - Booking records (booking_id, user_id, vehicle_id, pickup/dropoff, time, cost, distance, status)

**trips** - Trip requests (trip_id, user_id, locations, passenger_count, requirements)

**dispatches** - Vehicle assignments (dispatch_id, vehicle_id, trip_id, driver info, status)

## Deployment

**Backend:** Railway, Render, Fly.io, AWS Lambda, Google Cloud Run

**Frontend:** Vercel, Netlify, Cloudflare Pages

**Database:** Railway PostgreSQL, Supabase, AWS RDS

## License

Educational and demonstration purposes.

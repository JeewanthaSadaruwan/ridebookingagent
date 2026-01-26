# Ride Booking Agent - AI-Powered Ride Booking System

A full-stack ride booking application for Sri Lanka using **React**, **FastAPI**, and **SQLite (in-memory by default)**. Features an AI-powered conversational agent built with OpenAI GPT-4o and AWS Strands for natural language ride booking.

---

## 🏗️ Tech Stack

### Frontend
- **React 18** with **TypeScript**
- **Vite** for build tooling
- **TailwindCSS** for styling
- **React Router** for navigation
- **TanStack Query** for data fetching
- **Zustand** for state management
- **React Leaflet** for maps
- **Axios** for API calls

### Backend
- **FastAPI** (Python) REST API
- **JWT Authentication** with HTTP Bearer tokens
- **SQLite** database (in-memory by default via sqlite3)
- **OpenAI GPT-4o** for AI conversations
- **AWS Strands** agent framework
<!-- - **Google Maps API** for geocoding and routing -->
- **Google Calendar API** for bookings (optional)

### Database
- **SQLite** with the following tables:
  - `users` - User authentication and profiles
  - `bookings` - Ride booking records
  - `vehicles` - Available vehicles (50+ entries)

---

## 📋 Features

- ✅ **User Authentication** - Signup, login, JWT-based auth
- ✅ **AI Conversational Agent** - Natural language ride booking
- ✅ **Smart Location Detection** - Geocoding from text descriptions
- ✅ **Real-Time Vehicle Search** - 50+ vehicles with live availability
- ✅ **Route Calculation** - Distance, duration, and map visualization
- ✅ **Dynamic Pricing** - Distance and time-based cost estimation
- ✅ **Booking Management** - Create, view, and cancel bookings
- ✅ **Google Calendar Integration** - Auto-sync bookings (optional)
- ✅ **Interactive Maps** - Leaflet-based route visualization
- ✅ **Responsive Design** - Mobile-friendly interface

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 18+
- OpenAI API key
- Google Maps API key

### 1. Configure Environment Variables

Create a `.env` file in the project root:

```env
# Database
# Shared in-memory SQLite (default)
DATABASE_URL=file:ride_booking?mode=memory&cache=shared
# Or a persistent local file
# DATABASE_URL=ride_booking.db

# API Keys
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here

# JWT Secret (change in production)
SECRET_KEY=your-secret-key-change-this-in-production-2026
```

### 2. Install Backend Dependencies
```bash
pip install -r requirements.txt
```

### 3. Initialize Database
```bash
python -m db.init_db
```

This will create all necessary tables and populate the vehicles table. For in-memory runs, you will need to re-run this after each restart.
If you run the booking and vehicle services as separate processes, use a file-backed `DATABASE_URL` so both services share the same data.

### 4. Install Frontend Dependencies
```bash
cd frontend
npm install
```

### 5. (Optional) Set Up Google Calendar

For calendar integration:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project and enable Google Calendar API
3. Create OAuth 2.0 Client ID (Desktop App)
4. Download credentials and save as `credentials.json` in project root
5. Run authentication:
   ```bash
   python google_calendar_auth.py
   ```

---

## 🏃 Running the Application

### Start Backend API (Terminal 1)
```bash
python backend_api.py
```
Backend runs on: **http://localhost:8080**

### Start Booking Service (Terminal 2)
```bash
uvicorn microservices.booking_service.app:app --host 0.0.0.0 --port 9001
```
Booking service runs on: **http://localhost:9001**

### Start Vehicle Service (Terminal 3)
```bash
uvicorn microservices.vehicle_service.app:app --host 0.0.0.0 --port 9002
```
Vehicle service runs on: **http://localhost:9002**

### Start Frontend Dev Server (Terminal 2)
```bash
cd frontend
npm run dev
```
Frontend runs on: **http://localhost:3000**

### Access the Application
Open your browser and navigate to: **http://localhost:3000**

---

## 📁 Project Structure

```
ride-booking-agent/
├── agents/                 # AI agent logic
│   ├── booking_agent.py   # Strands agent with tools
│   └── __init__.py
├── auth/                   # Authentication
│   ├── auth.py            # User signup/login
│   └── __init__.py
├── config/                 # Configuration
│   ├── settings.py        # Environment variables
│   └── __init__.py
├── csv/                    # Data files
│   └── vehicles.csv       # Vehicle dataset
├── db/                     # Database
│   ├── database.py        # DB operations
│   ├── init_db.py         # DB initialization
│   └── __init__.py
├── frontend/              # React frontend
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── pages/        # Page components
│   │   ├── services/     # API services
│   │   ├── store/        # Zustand state
│   │   ├── types/        # TypeScript types
│   │   └── App.tsx       # Main app
│   ├── public/           # Static assets
│   ├── package.json      # NPM dependencies
│   └── vite.config.ts    # Vite config
├── models/                # AI models
│   ├── openai_model.py   # OpenAI integration
│   └── __init__.py
├── tools/                 # Agent tools
│   ├── book_vehicle.py
│   ├── calculate_route.py
│   ├── cancel_booking.py
│   ├── create_calendar_booking.py
│   ├── estimate_trip_cost.py
│   ├── filter_vehicles_by_constraints.py
│   ├── geocode_location.py
│   ├── get_current_datetime.py
│   ├── get_my_bookings.py
│   ├── list_available_vehicles.py
│   ├── list_calendar_bookings.py
│   ├── recommend_best_vehicle.py
│   └── __init__.py
├── backend_api.py         # FastAPI server
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
└── README.md             # This file
```

---

## 🔧 How It Works

### User Flow
1. **Sign up / Login** - Create account or login via the React frontend
2. **Start Conversation** - Chat with the AI agent about your ride needs
3. **Natural Language Input** - "I need a ride from Colombo to Kandy tomorrow at 9 AM"
4. **AI Processing** - Agent geocodes locations, calculates routes, finds vehicles
5. **Vehicle Selection** - AI recommends best vehicles based on your needs
6. **Booking Confirmation** - Confirm and create booking
7. **Manage Bookings** - View, track, or cancel bookings

### AI Agent Tools

The agent has access to 12 specialized tools:

1. **geocode_location** - Convert location names to coordinates
2. **calculate_route** - Get distance, duration, and route between points
3. **list_available_vehicles** - Search vehicles by location and time
4. **filter_vehicles_by_constraints** - Filter by type, capacity, price
5. **recommend_best_vehicle** - AI-powered vehicle recommendation
6. **estimate_trip_cost** - Calculate trip costs
7. **book_vehicle** - Create booking
8. **get_my_bookings** - List user's bookings
9. **cancel_booking** - Cancel existing booking
10. **get_current_datetime** - Get current time for scheduling
11. **create_calendar_booking** - Add to Google Calendar
12. **list_calendar_bookings** - View calendar events

### API Endpoints

#### Authentication
- `POST /api/auth/signup` - Create new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user profile

#### Agent
- `POST /api/agent/chat` - Send message to AI agent (streaming)

#### Locations
- `POST /api/locations/geocode` - Convert address to coordinates
- `POST /api/locations/route` - Calculate route between points

#### Vehicles
- `GET /api/vehicles` - List all vehicles
- `POST /api/vehicles/search` - Search available vehicles
- `POST /api/vehicles/recommend` - Get recommendations

#### Bookings
- `POST /api/bookings` - Create booking
- `GET /api/bookings` - List user bookings
- `GET /api/bookings/{id}` - Get booking details
- `DELETE /api/bookings/{id}` - Cancel booking

---

## 🗄️ Database Schema

### Users Table
```sql
CREATE TABLE users (
    user_id TEXT PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    full_name TEXT NOT NULL,
    phone TEXT NOT NULL,
    created_at TEXT NOT NULL,
    last_login TEXT
);
```

### Bookings Table
```sql
CREATE TABLE bookings (
    booking_id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    vehicle_id TEXT NOT NULL,
    pickup_location TEXT NOT NULL,
    dropoff_location TEXT NOT NULL,
    pickup_time TEXT NOT NULL,
    passenger_count INTEGER NOT NULL,
    distance_km REAL,
    duration_minutes INTEGER,
    estimated_cost REAL,
    special_requirements TEXT,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    calendar_event_id TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
);
```

### Vehicles Table
```sql
CREATE TABLE vehicles (
    vehicle_id TEXT PRIMARY KEY,
    type TEXT NOT NULL,
    capacity INTEGER NOT NULL,
    features TEXT,
    current_location TEXT,
    status TEXT NOT NULL,
    license_plate TEXT,
    year INTEGER,
    make TEXT,
    model TEXT
);
```

---

## 🛠️ Development

### Backend Development
```bash
# Install dependencies
pip install -r requirements.txt

# Run with auto-reload
uvicorn backend_api:app --reload --port 8080
```

### Frontend Development
```bash
cd frontend

# Install dependencies
npm install

# Run dev server with hot reload
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Environment Variables

The application requires the following environment variables in `.env`:

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | SQLite connection string or file path | Yes |
| `BOOKING_SERVICE_URL` | Booking service base URL | Yes |
| `VEHICLE_SERVICE_URL` | Vehicle service base URL | Yes |
| `SERVICE_TIMEOUT_SECONDS` | Service request timeout (seconds) | No |
| `OPENAI_API_KEY` | OpenAI API key for GPT-4o | Yes |
| `GOOGLE_MAPS_API_KEY` | Google Maps API key | Yes |
| `SECRET_KEY` | JWT secret for authentication | Yes |

---

## 📦 Deployment

### Backend (FastAPI)
Deploy to any platform supporting Python:
- **Railway** / **Render** / **Fly.io**
- **AWS Lambda** with Mangum
- **Google Cloud Run**
- **Heroku**

### Frontend (React)
Deploy to any static hosting:
- **Vercel** (recommended)
- **Netlify**
- **Cloudflare Pages**
- **AWS S3 + CloudFront**

---

## 🧪 Testing

### Test the Backend API
```bash
# Start the backend
python backend_api.py

# Test endpoints (in another terminal)
curl http://localhost:8080/api/vehicles
```

### Test Agent Conversation
1. Start both backend and frontend
2. Sign up / Login
3. Open chat and try:
   - "I need a ride from Colombo to Galle"
   - "Show me available luxury vehicles"
   - "Book a van for 6 people from Kandy to Nuwara Eliya"

---

## 📝 License

This project is for educational and demonstration purposes.

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## 📧 Support

For issues or questions, please open an issue on GitHub or contact the maintainers.

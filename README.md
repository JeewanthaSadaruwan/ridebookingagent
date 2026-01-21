# Ride Booking Agent - AI-Powered Ride Booking System

A full-stack ride booking application for Sri Lanka using **React**, **FastAPI**, and **PostgreSQL**. Features an AI-powered conversational agent built with OpenAI GPT-4o and AWS Strands for natural language ride booking.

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
- **PostgreSQL** database with psycopg2
- **OpenAI GPT-4o** for AI conversations
- **AWS Strands** agent framework
<!-- - **Google Maps API** for geocoding and routing -->
- **Google Calendar API** for bookings (optional)

### Database
- **PostgreSQL** with the following tables:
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
- PostgreSQL 13+
- OpenAI API key
- Google Maps API key

### 1. Install PostgreSQL

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

**macOS:**
```bash
brew install postgresql@15
brew services start postgresql@15
```

**Windows:**
Download and install from [postgresql.org](https://www.postgresql.org/download/)

### 2. Create Database
```bash
sudo -u postgres psql
CREATE DATABASE ride_booking;
CREATE USER ride_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE ride_booking TO ride_user;
\q
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
# Database
DATABASE_URL=postgresql://ride_user:your_password@localhost:5432/ride_booking

# API Keys
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here

# JWT Secret (change in production)
SECRET_KEY=your-secret-key-change-this-in-production-2026
```

### 4. Install Backend Dependencies
```bash
pip install -r requirements.txt
```

### 5. Initialize Database
```bash
python -m db.init_db
```

This will create all necessary tables and populate the vehicles table.

### 6. Install Frontend Dependencies
```bash
cd frontend
npm install
```

### 7. (Optional) Set Up Google Calendar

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
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Bookings Table
```sql
CREATE TABLE bookings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    vehicle_id VARCHAR(50) NOT NULL,
    vehicle_name VARCHAR(255),
    pickup_location VARCHAR(500) NOT NULL,
    dropoff_location VARCHAR(500) NOT NULL,
    pickup_time TIMESTAMP NOT NULL,
    estimated_cost DECIMAL(10, 2),
    distance DECIMAL(10, 2),
    duration VARCHAR(50),
    status VARCHAR(50) DEFAULT 'pending',
    calendar_event_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Vehicles Table
```sql
CREATE TABLE vehicles (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    type VARCHAR(100) NOT NULL,
    capacity INTEGER NOT NULL,
    base_price DECIMAL(10, 2),
    price_per_km DECIMAL(10, 2),
    available BOOLEAN DEFAULT TRUE,
    features TEXT[],
    current_location VARCHAR(255)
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
| `DATABASE_URL` | PostgreSQL connection string | Yes |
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

### Database
- **Railway PostgreSQL**
- **Supabase**
- **AWS RDS**
- **Google Cloud SQL**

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

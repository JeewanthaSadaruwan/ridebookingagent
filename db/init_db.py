"""Initialize the vehicle dispatch database with tables and mock data."""

import csv
import sqlite3
from pathlib import Path
from config.settings import DATABASE_URL

CSV_PATH = (
    Path(__file__).resolve().parent.parent
    / "microservices"
    / "vehicle_service"
    / "data"
    / "vehicles.csv"
)


def _connect():
    conn = sqlite3.connect(
        DATABASE_URL,
        uri=DATABASE_URL.startswith("file:"),
        check_same_thread=False,
    )
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_database(reset: bool = False):
    """Create database tables and populate with data from CSV files."""
    conn = _connect()
    cursor = conn.cursor()
    
    # Check and add missing columns (migration)
    def add_column_if_not_exists(table_name, column_name, column_type):
        """Add a column to a table if it doesn't exist."""
        try:
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = {row["name"] for row in cursor.fetchall()}
            if column_name not in columns:
                cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}")
                conn.commit()
                print(f"✅ Added column '{column_name}' to table '{table_name}'")
        except sqlite3.Error:
            # Table might not exist yet, that's okay
            conn.rollback()
            pass
    
    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            full_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            created_at TEXT NOT NULL,
            last_login TEXT
        )
    """)
    
    # Create vehicles table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vehicles (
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
        )
    """)
    
    # Create trips table with user_id
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trips (
            trip_id TEXT PRIMARY KEY,
            user_id TEXT,
            pickup_location TEXT NOT NULL,
            dropoff_location TEXT NOT NULL,
            passenger_count INTEGER NOT NULL,
            requested_time TEXT NOT NULL,
            special_requirements TEXT,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)
    
    # Create dispatches table with user_id
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dispatches (
            dispatch_id TEXT PRIMARY KEY,
            vehicle_id TEXT NOT NULL,
            trip_id TEXT,
            user_id TEXT,
            driver_name TEXT NOT NULL,
            driver_contact TEXT NOT NULL,
            dispatch_time TEXT NOT NULL,
            estimated_arrival TEXT NOT NULL,
            status TEXT NOT NULL,
            completed_at TEXT,
            FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id),
            FOREIGN KEY (trip_id) REFERENCES trips(trip_id),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)
    
    # Create bookings table for complete booking records
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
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
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS booking_chat_summaries (
            summary_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            booking_id TEXT NOT NULL UNIQUE,
            session_id TEXT,
            vehicle_name TEXT,
            vehicle_id TEXT,
            vehicle_type TEXT,
            pickup_location TEXT,
            dropoff_location TEXT,
            pickup_time TEXT,
            estimated_cost REAL,
            distance_km REAL,
            duration_minutes REAL,
            status TEXT,
            summary TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            history_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            session_id TEXT NOT NULL UNIQUE,
            summary TEXT NOT NULL,
            last_message TEXT,
            messages TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    add_column_if_not_exists('chat_history', 'messages', 'TEXT')
    
    # Migration: Add user_id to dispatches if it doesn't exist
    add_column_if_not_exists('dispatches', 'user_id', 'TEXT')
    
    # Check if data already exists
    cursor.execute("SELECT COUNT(*) FROM vehicles")
    vehicle_count = cursor.fetchone()[0]
    
    if reset and vehicle_count > 0:
        print("⚠️  Database already contains data. Clearing existing data...")
        cursor.execute("DELETE FROM dispatches")
        cursor.execute("DELETE FROM bookings")
        cursor.execute("DELETE FROM trips")
        cursor.execute("DELETE FROM booking_chat_summaries")
        cursor.execute("DELETE FROM chat_history")
        cursor.execute("DELETE FROM vehicles")
        conn.commit()
        print("✅ Existing data cleared.")
    
    # Load vehicles from CSV (only if table is empty or reset is requested)
    vehicles_csv = CSV_PATH
    if vehicles_csv.exists() and (reset or vehicle_count == 0):
        with open(vehicles_csv, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            vehicles = []
            for row in reader:
                # Convert semicolon-separated features to comma-separated
                features = row['features'].replace(';', ',')
                vehicles.append((
                    row['vehicle_id'],
                    row['type'],
                    int(row['capacity']),
                    features,
                    row['current_location'],
                    row['status'],
                    row['license_plate'],
                    int(row['year']),
                    row['make'],
                    row['model']
                ))

            cursor.executemany("""
                INSERT OR IGNORE INTO vehicles (vehicle_id, type, capacity, features, current_location, 
                                    status, license_plate, year, make, model)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, vehicles)
            print(f"   ✅ Loaded {len(vehicles)} vehicles from CSV")
    
    conn.commit()
    cursor.close()
    conn.close()
    print(f"\n✅ Database initialized successfully!")


if __name__ == "__main__":
    init_database(reset=True)

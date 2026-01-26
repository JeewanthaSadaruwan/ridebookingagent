"""FastAPI microservice for vehicle operations."""

from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from typing import Optional

from fastapi import FastAPI, HTTPException

from db.database import get_available_vehicles, get_vehicle_by_id


app = FastAPI(title="Vehicle Service", version="1.0.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/vehicles")
def list_vehicles(location: str = "", vehicle_type: str = "") -> dict:
    try:
        vehicles = get_available_vehicles(location=location, vehicle_type=vehicle_type)
        return {"data": vehicles}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/vehicles/{vehicle_id}")
def vehicle_by_id(vehicle_id: str) -> dict:
    record = get_vehicle_by_id(vehicle_id)
    if not record:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return {"data": record}

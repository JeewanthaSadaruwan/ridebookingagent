"""Initialize in-memory DB for vehicle_service."""

import csv
from pathlib import Path

from .database import ensure_schema, get_db_connection

CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "vehicles.csv"


def init_database() -> None:
    ensure_schema()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM vehicles")

    if CSV_PATH.exists():
        with CSV_PATH.open("r", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            rows = []
            for row in reader:
                rows.append(
                    (
                        row["vehicle_id"],
                        row["type"],
                        int(row["capacity"]),
                        row["features"].replace(";", ","),
                        row.get("current_location") or "",
                        row["status"],
                        row.get("license_plate") or "",
                        int(row["year"]) if row.get("year") else None,
                        row.get("make") or "",
                        row.get("model") or "",
                    )
                )

            cursor.executemany(
                """
                INSERT INTO vehicles (
                    vehicle_id,
                    type,
                    capacity,
                    features,
                    current_location,
                    status,
                    license_plate,
                    year,
                    make,
                    model
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                rows,
            )

    conn.commit()

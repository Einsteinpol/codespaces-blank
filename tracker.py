from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional


@dataclass
class LocationUpdate:
    serial_number: str
    latitude: float
    longitude: float
    recorded_at: str
    note: Optional[str] = None


class PhoneTracker:
    def __init__(self, db_path: str = "phones.db"):
        self.db_path = Path(db_path)
        self._initialize_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _initialize_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS phones (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    alias TEXT NOT NULL,
                    serial_number TEXT NOT NULL UNIQUE,
                    phone_number TEXT NOT NULL UNIQUE,
                    status TEXT NOT NULL DEFAULT 'active'
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS location_updates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    serial_number TEXT NOT NULL,
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    recorded_at TEXT NOT NULL,
                    note TEXT,
                    FOREIGN KEY(serial_number) REFERENCES phones(serial_number)
                )
                """
            )
            conn.commit()

    def register_phone(
        self,
        alias: str,
        serial_number: str,
        phone_number: str,
        status: str = "active",
    ) -> dict:
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR REPLACE INTO phones(alias, serial_number, phone_number, status) VALUES (?, ?, ?, ?)",
                (alias, serial_number, phone_number, status),
            )
            conn.commit()
            return {
                "id": cursor.lastrowid,
                "alias": alias,
                "serial_number": serial_number,
                "phone_number": phone_number,
                "status": status,
            }

    def update_location(
        self,
        serial_number: str,
        latitude: float,
        longitude: float,
        note: Optional[str] = None,
    ) -> dict:
        timestamp = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO location_updates(serial_number, latitude, longitude, recorded_at, note) VALUES (?, ?, ?, ?, ?)",
                (serial_number, latitude, longitude, timestamp, note),
            )
            conn.commit()
        return {
            "serial_number": serial_number,
            "latitude": latitude,
            "longitude": longitude,
            "recorded_at": timestamp,
            "note": note,
        }

    def list_phones(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT alias, serial_number, phone_number, status FROM phones ORDER BY alias"
            ).fetchall()
            return [dict(row) for row in rows]

    def locate_device(self, serial_number: str) -> Optional[dict]:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT
                    p.alias,
                    p.serial_number,
                    p.phone_number,
                    l.latitude,
                    l.longitude,
                    l.recorded_at,
                    l.note
                FROM phones AS p
                LEFT JOIN location_updates AS l
                    ON p.serial_number = l.serial_number
                WHERE p.serial_number = ?
                ORDER BY l.recorded_at DESC
                LIMIT 1
                """,
                (serial_number,),
            ).fetchone()
            return dict(row) if row else None

    def get_history_by_serial(self, serial_number: str) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT serial_number, latitude, longitude, recorded_at, note FROM location_updates WHERE serial_number = ? ORDER BY recorded_at DESC",
                (serial_number,),
            ).fetchall()
            return [dict(row) for row in rows]

    def get_phone(self, phone_number: str) -> Optional[dict]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT alias, serial_number, phone_number, status FROM phones WHERE phone_number = ?",
                (phone_number,),
            ).fetchone()
            return dict(row) if row else None

    def get_phone_by_serial(self, serial_number: str) -> Optional[dict]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT alias, serial_number, phone_number, status FROM phones WHERE serial_number = ?",
                (serial_number,),
            ).fetchone()
            return dict(row) if row else None

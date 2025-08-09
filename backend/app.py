from __future__ import annotations

import os
import random
import sqlite3
import time
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any

from flask import Flask, jsonify, request, Response
from flask_cors import CORS
from flasgger import Swagger, swag_from

app = Flask(__name__)
Swagger(app)
# Allow dev frontends; restrict in production
CORS(app, resources={r"/*": {"origins": [
    "http://localhost:8080",
    "http://127.0.0.1:8080",
    "http://localhost:8081",
    "http://127.0.0.1:8081",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]}})


# Simple in-memory simulated state
START_TIME_EPOCH_S = int(time.time())

# SQLite persistence for consumption history
_DB_PATH = os.path.join(os.path.dirname(__file__), "data.db")


def _init_db() -> None:
    os.makedirs(os.path.dirname(_DB_PATH), exist_ok=True)
    with sqlite3.connect(_DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS consumption_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                t TEXT NOT NULL,
                v REAL NOT NULL
            );
            """
        )
        conn.commit()


def _db_insert_consumption(timestamp_iso: str, value_kw: float) -> None:
    with sqlite3.connect(_DB_PATH) as conn:
        conn.execute(
            "INSERT INTO consumption_history (t, v) VALUES (?, ?)",
            (timestamp_iso, float(value_kw)),
        )
        conn.commit()


def _db_get_history(limit: int = 200) -> List[Dict[str, Any]]:
    with sqlite3.connect(_DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT t, v FROM consumption_history ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    # Reverse to chronological order
    data = [{"t": r["t"], "v": r["v"]} for r in reversed(rows)]
    return data


def _db_count_history() -> int:
    with sqlite3.connect(_DB_PATH) as conn:
        (cnt,) = conn.execute("SELECT COUNT(*) FROM consumption_history").fetchone()
    return int(cnt)


def _seed_history_if_empty(num_points: int = 30, step_seconds: int = 5) -> None:
    if _db_count_history() > 0:
        return
    # Seed with a gentle random walk over past times
    now = datetime.now(timezone.utc)
    value = random.uniform(2.0, 8.0)
    points: List[Dict[str, Any]] = []
    for i in range(num_points, 0, -1):
        value += random.uniform(-0.8, 0.8)
        value = max(0.5, min(value, 12.0))
        ts = (now - timedelta(seconds=i * step_seconds)).isoformat()
        points.append({"t": ts, "v": round(value, 2)})
    for p in points:
        _db_insert_consumption(p["t"], p["v"])


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _simulate_grid() -> Dict[str, Any]:
    load_mw = round(random.uniform(1200, 4500), 1)
    renewable_pct = round(random.uniform(10, 80), 1)
    # Derive status by thresholds
    if load_mw < 2500:
        status = "Normal"
    elif load_mw < 3800:
        status = "High Demand"
    else:
        status = "Critical"
    return {
        "status": status,
        "load_mw": load_mw,
        "renewable_pct": renewable_pct,
    }


def _simulate_stations(num_stations: int = 6) -> List[Dict[str, Any]]:
    stations = []
    for i in range(1, num_stations + 1):
        total_spots = random.choice([6, 8, 10])
        available = random.randint(0, total_spots)
        status = "Available" if available > 0 else "Full"
        stations.append({
            "id": f"CS-{i:02d}",
            "name": f"Station {i}",
            "available_spots": available,
            "total_spots": total_spots,
            "status": status,
        })
    return stations


def _simulate_user_consumption() -> Dict[str, Any]:
    # Random consumption value
    current_kw = round(random.uniform(1.5, 12.0), 2)
    ts = _now_iso()
    _db_insert_consumption(ts, current_kw)
    return {
        "current_consumption_kw": current_kw,
        "session_active": random.random() > 0.1,
    }


BATTERY_KWH = 75.0
MI_PER_KWH = 3.5


def _simulate_home_and_car() -> Dict[str, Any]:
    # Simulate car state of charge and charging power
    soc_pct = round(random.uniform(20.0, 90.0), 1)
    charging_kw = round(random.choice([0.0, 3.6, 7.2, 0.0, 0.0]), 1)
    est_miles = int((soc_pct / 100.0) * BATTERY_KWH * MI_PER_KWH)

    # Simulate basic home loads (Watts)
    base_loads = [
        {"name": "Refrigerator", "power_w": random.randint(80, 160), "category": "essential"},
        {"name": "WiFi Router", "power_w": random.randint(8, 15), "category": "standby"},
        {"name": "TV Standby", "power_w": random.randint(3, 9), "category": "standby"},
        {"name": "Basement Light", "power_w": random.choice([0, 9, 12, 0]), "category": "lighting"},
        {"name": "Garage Heater", "power_w": random.choice([0, 0, 500, 0]), "category": "heating"},
        {"name": "Laptop Charger", "power_w": random.choice([0, 25, 45, 0]), "category": "devices"},
    ]
    loads = []
    for l in base_loads:
        is_on = l["power_w"] > 0
        is_wasteful = is_on and (l["category"] in ("standby", "lighting") and l["power_w"] <= 15)
        loads.append({
            "name": l["name"],
            "power_w": l["power_w"],
            "on": is_on,
            "category": l["category"],
            "wasteful": is_wasteful,
        })
    home_kw = round(sum(l["power_w"] for l in loads) / 1000.0, 3)

    return {
        "home": {
            "total_kw": home_kw,
            "loads": loads,
        },
        "car": {
            "soc_pct": soc_pct,
            "charging_kw": charging_kw,
            "est_range_miles": est_miles,
        },
    }


def _generate_alerts(grid: Dict[str, Any], stations: List[Dict[str, Any]], user: Dict[str, Any], home: Dict[str, Any], car: Dict[str, Any]) -> List[Dict[str, Any]]:
    alerts: List[Dict[str, Any]] = []
    total_available = sum(s["available_spots"] for s in stations)

    if grid["status"] == "Critical":
        alerts.append({
            "level": "critical",
            "code": "GRID_CRITICAL",
            "message": "Grid is in critical demand. Consider delaying charging.",
        })
    elif grid["status"] == "High Demand":
        alerts.append({
            "level": "warning",
            "code": "GRID_HIGH",
            "message": "Grid demand is high. Charging rates may be limited.",
        })

    if user.get("current_consumption_kw", 0) >= 10.0:
        alerts.append({
            "level": "warning",
            "code": "USER_HIGH_CONSUMPTION",
            "message": "Your current consumption exceeds 10 kW.",
        })

    if total_available <= 3:
        alerts.append({
            "level": "info",
            "code": "STATIONS_SCARCE",
            "message": "Few charging spots available nearby.",
        })

    wasteful = [l for l in home.get("loads", []) if l.get("wasteful")]
    if wasteful:
        alerts.append({
            "level": "info",
            "code": "WASTEFUL_LOADS",
            "message": f"{len(wasteful)} low-value loads detected (e.g., standby/lighting).",
        })

    if car.get("charging_kw", 0) > 0 and car.get("soc_pct", 0) >= 85:
        alerts.append({
            "level": "warning",
            "code": "CAR_NEARLY_FULL",
            "message": "EV SoC >= 85% while charging. Consider stopping to save costs.",
        })

    return alerts


def _auth_ok() -> bool:
    token = request.headers.get("Authorization", "").replace("Bearer ", "").strip()
    expected = os.getenv("API_TOKEN")
    return (expected is None) or (token == expected)


@app.get("/health")
@swag_from({
    'summary': 'Health check',
    'responses': {200: {'description': 'OK'}},
})
def health() -> Any:
    return jsonify({"status": "ok", "started": START_TIME_EPOCH_S})


@app.get("/history")
@swag_from({
    'summary': 'Get consumption history',
    'parameters': [
        {'name': 'limit', 'in': 'query', 'schema': {'type': 'integer'}, 'required': False}
    ],
    'responses': {200: {'description': 'History returned'}},
})
def history() -> Any:
    if not _auth_ok():
        return jsonify({"error": "unauthorized"}), 401
    try:
        limit = int(request.args.get("limit", 200))
    except Exception:
        limit = 200
    limit = max(1, min(limit, 1000))
    data = _db_get_history(limit)
    return jsonify({"consumption_kw": data, "limit": limit})


@app.get("/export")
@swag_from({
    'summary': 'Export consumption history CSV',
    'parameters': [
        {'name': 'limit', 'in': 'query', 'schema': {'type': 'integer'}, 'required': False}
    ],
    'responses': {200: {'description': 'CSV file'}},
})
def export_csv() -> Any:
    if not _auth_ok():
        return Response("unauthorized", status=401)
    limit_q = request.args.get("limit")
    try:
        limit = int(limit_q) if limit_q is not None else 1000
    except Exception:
        limit = 1000
    limit = max(1, min(limit, 10000))
    rows = _db_get_history(limit)
    lines = ["t,v"] + [f"{r['t']},{r['v']}" for r in rows]
    csv_data = "\n".join(lines)
    return Response(csv_data, mimetype="text/csv", headers={
        "Content-Disposition": "attachment; filename=consumption.csv"
    })


@app.get("/status")
@swag_from({
    'summary': 'Get current status',
    'responses': {200: {'description': 'Current grid, stations, user, alerts'}}
})
def status() -> Any:
    if not _auth_ok():
        return jsonify({"error": "unauthorized"}), 401
    grid = _simulate_grid()
    stations = _simulate_stations()
    user = _simulate_user_consumption()
    hc = _simulate_home_and_car()
    home = hc["home"]
    car = hc["car"]

    history_points = _db_get_history(200)
    alerts = _generate_alerts(grid, stations, user, home, car)

    response = {
        "timestamp": _now_iso(),
        "grid": grid,
        "stations": stations,
        "user": user,
        "home": home,
        "car": car,
        "history": {"consumption_kw": history_points},
        "alerts": alerts,
    }
    return jsonify(response)


if __name__ == "__main__":
    # Initialize DB, seed if empty, then run API for local dev
    _init_db()
    _seed_history_if_empty()
    app.run(host="0.0.0.0", port=5000, debug=True) 
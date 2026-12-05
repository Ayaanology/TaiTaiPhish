import subprocess
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl

from backend.scanner import scan_url

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "fraudurl_history.db"

app = FastAPI(title="FraudURL Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def initialize_database():
    with sqlite3.connect(DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                verdict TEXT,
                probability REAL,
                domain TEXT,
                reasons TEXT,
                created_at TEXT
            )
        """)


initialize_database()


class ScanRequest(BaseModel):
    url: HttpUrl


@app.get("/api/health")
def health():
    return {"status": "online", "engine": "FraudURL"}


@app.post("/api/scan")
def analyze(request: ScanRequest):
    url = str(request.url)

    try:
        result = scan_url(url)

        verdict = result.get("fraud_verdict", "REVIEW")
        probability = result.get("fraud_probability")
        domain = result.get("registrable_domain", "")
        reasons = result.get("top_reasons", [])

        with sqlite3.connect(DB) as conn:
            cursor = conn.execute(
                """INSERT INTO scans
                (url, verdict, probability, domain, reasons, created_at)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    url,
                    verdict,
                    probability,
                    domain,
                    json.dumps(reasons),
                    datetime.now(timezone.utc).isoformat()
                )
            )

            scan_id = cursor.lastrowid

        return {
            "id": scan_id,
            "url": url,
            "verdict": verdict,
            "probability": probability,
            "domain": domain,
            "reasons": reasons
        }

    except subprocess.TimeoutExpired:
        raise HTTPException(504, "URL analysis timed out")
    except Exception as exc:
        raise HTTPException(500, str(exc))


@app.get("/api/history")
def history():
    with sqlite3.connect(DB) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM scans ORDER BY id DESC LIMIT 50"
        ).fetchall()

    return [dict(row) for row in rows]


@app.delete("/api/history")
def clear_history():
    with sqlite3.connect(DB) as conn:
        conn.execute("DELETE FROM scans")

    return {"message": "History cleared"}

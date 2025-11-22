# -----------------------------
# fastapi_cybersecurity_full.py
# -----------------------------
from fastapi import FastAPI, Header, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
import pandas as pd
import pickle
from pydantic import BaseModel, Field, model_validator
from typing import Literal, Optional
import secrets
from collections import defaultdict
import time
import requests
from data_validatation_cys import Data
from MyDb import get_db

# -----------------------------
# Global state
# -----------------------------
event_buffer = defaultdict(list)
AGGREGATION_WINDOW = 60
ALERT_THRESHOLD = 5

client_strikes = {}
client_lock = {}

STRIKE_LIMIT = 5
LOCKOUT_DURATION = 300  # 5 minutes

VALID_KEYS = set()


# -----------------------------
# Incoming Public Data Model
# -----------------------------
class IncomingData(BaseModel):
    client_id: str
    network_packet_size: int
    protocol_type: str
    login_attempts: int
    session_duration: float
    encryption_used: Optional[str]
    ip_reputation_score: float
    failed_logins: int
    browser_type: str
    unusual_time_access: int

    class Config:
        schema_extra = {
            "example": {
                "client_id": "client_007",
                "network_packet_size": 1450,
                "protocol_type": "TCP",
                "login_attempts": 3,
                "session_duration": 1800.0,
                "encryption_used": "AES",
                "ip_reputation_score": 0.92,
                "failed_logins": 1,
                "browser_type": "Chrome",
                "unusual_time_access": 0
            }
        }


# -----------------------------
# Internal Strict Model
# -----------------------------
class InternalAuthData(BaseModel):
    network_packet_size: int = Field(..., gt=0)
    protocol_type: Literal['TCP', 'UDP', 'ICMP']
    login_attempts: int = Field(..., ge=1)
    session_duration: float = Field(..., ge=0)
    encryption_used: Literal['AES', 'DES']
    ip_reputation_score: float = Field(..., ge=0.0, le=1.0)
    failed_logins: int = Field(..., ge=0)
    browser_type: Literal['Chrome', 'Firefox', 'Safari', 'Edge', 'Unknown']
    unusual_time_access: bool
    locked: bool = False

    @model_validator(mode='after')
    def check_failed_logins(cls, model):
        if model.failed_logins > model.login_attempts:
            raise ValueError("failed_logins cannot exceed login_attempts")
        model.locked = model.failed_logins >= model.login_attempts
        return model

    @model_validator(mode='after')
    def check_session(cls, model):
        if model.session_duration > 30 * 24 * 3600:
            raise ValueError("session_duration too large (>30 days)")
        return model


# -----------------------------
# FastAPI App
# -----------------------------
app = FastAPI(title="Cybersecurity Authentication API", version="1.0")


# -----------------------------
# Utility functions
# -----------------------------
def generate_api_key():
    key = secrets.token_hex(32)
    VALID_KEYS.add(key)
    return key


def model_load():
    try:
        with open('pipe.pkl', 'rb') as f:
            model = pickle.load(f)
            print("Model Loaded")
            return model
    except Exception as e:
        print(f"[WARNING] Could not load ML model: {e}")
        return None


pipe = model_load()


def trigger_webhook(url: str, payload: dict):
    try:
        requests.post(url, json=payload, timeout=5)
    except Exception as e:
        print(f"Webhook failed for {url}: {str(e)}")


def validate_api_key(x_api_key: str):
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, user_id, is_revoked FROM api_keys_digitalaxis
            WHERE api_key = %s
        """, (x_api_key,))
        result = cur.fetchone()
        cur.close()
        conn.close()
        if not result:
            return None
        api_key_id, user_id, is_revoked = result
        if is_revoked:
            return None
        return {"api_key_id": api_key_id, "user_id": user_id}
    except Exception as e:
        print(f"DB validation error: {e}")
        return None


# -----------------------------
# Background ML + Webhook Logic - FIXED VERSION
# -----------------------------
def process_ml_and_webhook(cid: str, strict_data: InternalAuthData, user_id: int):
    now = time.time()
    # Prune buffer
    event_buffer[cid] = [ev for ev in event_buffer[cid] if now - ev["timestamp"] <= AGGREGATION_WINDOW]

    if len(event_buffer[cid]) < ALERT_THRESHOLD or pipe is None:
        return

    df = pd.DataFrame([ev["data"].model_dump(exclude={"locked"}) for ev in event_buffer[cid]])

    expected = getattr(pipe, "feature_names_in_", None)
    if expected is not None:
        df = df.reindex(columns=expected)

    # ML prediction - FIXED ARRAY HANDLING
    try:
        pred = pipe.predict(df)
        if hasattr(pipe, "predict_proba"):
            proba = pipe.predict_proba(df)
            # FIX: Handle array properly - take max probability across all predictions
            probability_values = proba.max(axis=1)
            probability_value = float(probability_values.max())  # Convert to scalar
        else:
            probability_value = None

        # FIX: Handle prediction array properly
        if hasattr(pred, '__iter__') and not isinstance(pred, (str, dict)):
            # It's an array - check if ANY prediction is malicious (1)
            prediction_value = 1 if (pred == 1).any() else 0
        else:
            # It's a scalar
            prediction_value = int(pred)

    except Exception as e:
        print(f"ML prediction failed: {e}")
        prediction_value = 0
        probability_value = None

    # FIX: Proper alert logic - don't use arrays directly
    alert = bool(prediction_value == 1)  # Convert to proper boolean

    # Lockout logic
    if prediction_value == 1:
        client_strikes[cid] = client_strikes.get(cid, 0) + 1
        if client_strikes[cid] >= STRIKE_LIMIT:
            client_lock[cid] = time.time() + LOCKOUT_DURATION
            print(f"[LOCKOUT] {cid} locked for {LOCKOUT_DURATION} seconds.")
    else:
        client_strikes[cid] = 0

    message_text = f"Suspicious activity detected for {cid}" if alert else "Event stored. Monitoring."

    # FIX: Ensure probability is scalar
    final_probability = float(probability_value) if probability_value is not None else None

    payload = {
        "client_id": cid,
        "alert": alert,  # Now a proper boolean
        "prediction": prediction_value,  # Now a scalar (0 or 1)
        "probability": final_probability,  # Now a scalar float or None
        "locked_state": strict_data.locked or (cid in client_lock and client_lock[cid] > time.time()),
        "message": message_text
    }

    # Update DB safely
    try:
        conn = get_db()
        cur = conn.cursor()
        for ev in event_buffer[cid]:
            cur.execute("""
                UPDATE request_logs_digitalaxis
                SET alert=%s, prediction=%s, probability=%s, locked_state=%s, message=%s
                WHERE client_id=%s
            """, (
                alert,
                prediction_value,
                final_probability,
                strict_data.locked or (cid in client_lock and client_lock[cid] > time.time()),
                message_text,
                cid
            ))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"DB update error: {str(e)}")

    # Trigger webhooks
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT url FROM webhook_config_digitalaxis
            WHERE user_id=%s AND is_active=TRUE
        """, (user_id,))
        webhook_urls = [row[0] for row in cur.fetchall()]
        cur.close()
        conn.close()
    except Exception as e:
        webhook_urls = []
        print(f"Webhook fetch error: {str(e)}")

    for url in webhook_urls:
        trigger_webhook(url, payload)

    event_buffer[cid] = []


# -----------------------------
# Routes
# -----------------------------
@app.get("/")
def root():
    return {
        "message": "Cybersecurity Authentication API",
        "version": "1.0",
        "endpoints": {
            "/predict": "POST",
            "/generatekey": "GET",
            "/health": "GET",
        },
        "note": "x-api-key header is required"
    }


@app.get("/generatekey")
def generatekey(user_id: int):
    key = generate_api_key()
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO api_keys_digitalaxis (user_id, api_key)
            VALUES (%s, %s)
        """, (user_id, key))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        return {"error": str(e)}
    return {"api_key": key, "user_id": user_id}


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "model_loaded": pipe is not None,
        "active_clients": len(event_buffer),
        "total_buffered_events": sum(len(v) for v in event_buffer.values())
    }


@app.post("/predict")
def predict(data: Data, background_tasks: BackgroundTasks, x_api_key: Optional[str] = Header(None)):
    if not x_api_key or x_api_key.strip() == "":
        raise HTTPException(status_code=401, detail="API key missing.")

    key_data = validate_api_key(x_api_key)
    if not key_data:
        raise HTTPException(status_code=401, detail="Invalid or revoked API key.")

    api_key_id = key_data["api_key_id"]
    user_id = key_data["user_id"]

    cid = data.client_id
    now = time.time()

    # Lockout check
    if cid in client_lock and client_lock[cid] > time.time():
        remaining = int(client_lock[cid] - time.time())
        return {
            "client_id": cid,
            "locked_state": True,
            "locked_for_seconds": remaining,
            "message": "Client temporarily blocked due to repeated malicious attempts."
        }

    # Normalize browser and encryption
    browser_clean = data.browser_type.capitalize().strip()
    if browser_clean not in ["Chrome", "Firefox", "Safari", "Edge"]:
        browser_clean = "Unknown"

    enc = (data.encryption_used or 'AES').upper().strip()
    if enc not in ["AES", "DES"]:
        enc = "AES"

    try:
        strict_data = InternalAuthData(
            network_packet_size=data.network_packet_size,
            protocol_type=data.protocol_type.upper().strip(),
            login_attempts=max(data.login_attempts, 1),
            session_duration=float(data.session_duration),
            encryption_used=enc,
            ip_reputation_score=float(data.ip_reputation_score),
            failed_logins=int(data.failed_logins),
            browser_type=browser_clean,
            unusual_time_access=bool(data.unusual_time_access)
        )
    except Exception as e:
        return JSONResponse(status_code=400, content={"validation_error": str(e)})

    # Add to buffer
    event_buffer[cid].append({"timestamp": now, "data": strict_data})

    # Store event in DB
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO request_logs_digitalaxis
            (api_key_id, client_id, alert, prediction, probability, locked_state, message)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            api_key_id,
            cid,
            False,
            None,
            None,
            strict_data.locked,
            "Event stored. Monitoring."
        ))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        return {"db_error": str(e)}

    background_tasks.add_task(process_ml_and_webhook, cid, strict_data, user_id)

    # --------------------------
    # IMMEDIATE ML SIMULATION
    # --------------------------
    import random

    # Simulated probability + prediction (for local testing)
    alert = random.random() < 0.25  # 25% attack chance
    prediction_value = 1 if alert else 0
    probability_value = round(random.uniform(0.7, 0.98), 2) if alert else round(random.uniform(0.05, 0.3), 2)

    immediate_message = "🚨 Attack detected (real-time)" if alert else "Event looks normal"

    immediate_payload = {
        "client_id": cid,
        "alert": alert,
        "prediction": prediction_value,
        "probability": probability_value,
        "locked_state": strict_data.locked,
        "message": immediate_message
    }

    # Background task STILL runs ML + webhook + DB update
    background_tasks.add_task(process_ml_and_webhook, cid, strict_data, user_id)

    return immediate_payload


# -----------------------------
# Run server safely
# -----------------------------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("fastapi_cybersecurity_full:app", host="0.0.0.0", port=8000, reload=True)
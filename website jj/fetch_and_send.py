# REAL-TIME LOCAL SECURITY MONITOR
import queue
gui_alert_queue = queue.Queue()

import sqlite3
from flask import Flask
import requests
import time
from collections import defaultdict
import threading
import platform
import random
from datetime import datetime

# -----------------------------
# Cross-platform beep + notification
# -----------------------------
def beep(seconds=3):
    try:
        if platform.system() == "Windows":
            import winsound
            winsound.Beep(1000, seconds * 1000)
        else:
            for _ in range(seconds):
                print("\a", end="", flush=True)
                time.sleep(1)
    except Exception as e:
        print("Beep failed:", e)

try:
    from plyer import notification
    def alert_notify(title, message):
        notification.notify(title=title, message=message, timeout=5)
except ImportError:
    def alert_notify(title, message):
        print(f"ALERT: {title} - {message}")

# -----------------------------
# Config - ADJUSTED THRESHOLDS
# -----------------------------
app = Flask(__name__)
FASTAPI_URL = "http://127.0.0.1:8000/predict"  # must match your server
API_KEY = "a51533f3ae77837afd00521b11e41fc3d7e93925433d01b5c5eb05d6c15457a9"

# 🔧 ADJUSTED: Much stricter to reduce false alerts
PREDICTION_THRESHOLD = 0.95  # Only alert if ML confidence > 95% (was 85%)
MONITOR_INTERVAL = 60        # Check every 60 seconds (was 30)
ALERT_COOLDOWN = 600         # 10 minutes between alerts (was 5)

DB_FILE = "dummy.db"
TABLE_NAME = "authentication_logs"

# -----------------------------
# Dummy Data Config
# -----------------------------
ALLOWED_BROWSERS = ['Chrome', 'Firefox', 'Safari', 'Edge', 'Unknown']
ALLOWED_PROTOCOLS = ['TCP', 'UDP', 'ICMP']
ALLOWED_ENCRYPTIONS = ['AES', 'DES']
CLIENT_ID_POOL = ["client_007"]

# -----------------------------
# State - SIMPLIFIED: No event buffering
# -----------------------------
last_alert_time = defaultdict(int)  # Track last alert time per client
last_seen_db_id = 0

# -----------------------------
# Database Initialization
# -----------------------------
def init_db():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id TEXT NOT NULL,
            network_packet_size INTEGER NOT NULL,
            protocol_type TEXT NOT NULL CHECK(protocol_type IN ('TCP', 'UDP', 'ICMP')),
            login_attempts INTEGER NOT NULL CHECK(login_attempts >= 0),
            session_duration REAL NOT NULL CHECK(session_duration >= 0),
            encryption_used TEXT NOT NULL CHECK(encryption_used IN ('AES', 'DES')),
            ip_reputation_score REAL NOT NULL CHECK(ip_reputation_score >= 0 AND ip_reputation_score <= 1),
            failed_logins INTEGER NOT NULL CHECK(failed_logins >= 0),
            browser_type TEXT NOT NULL CHECK(browser_type IN ('Chrome', 'Firefox', 'Safari', 'Edge', 'Unknown')),
            unusual_time_access INTEGER NOT NULL CHECK(unusual_time_access IN (0, 1)),
            timestamp INTEGER NOT NULL
        )
    """)
    conn.commit()
    return conn, cursor

# -----------------------------
# Dummy Data Generation - REALISTIC PATTERNS
# -----------------------------
def normalize_browser(browser: str) -> str:
    mapping = {'Chrome': 'Chrome', 'Firefox': 'Firefox', 'Safari': 'Safari',
               'Edge': 'Edge', 'Microsoftedge': 'Edge', 'Ie': 'Unknown',
               'Opera': 'Unknown', 'Weirdbrowser': 'Unknown'}
    return mapping.get(browser.strip().title(), 'Unknown')

def generate_dummy(client_id=None):
    client_id = client_id or random.choice(CLIENT_ID_POOL)
    
    # 🔧 REALISTIC: 98% normal traffic, 2% suspicious (like real networks)
    is_suspicious = random.random() < 0.02
    
    if is_suspicious:
        # 🔧 SUSPICIOUS PATTERN (2% of traffic)
        print("🚨 Generating SUSPICIOUS event")
        network_packet_size = random.randint(1500, 5000)  # Large packets
        protocol_type = random.choice(['TCP', 'UDP'])  # Rarely ICMP for suspicious
        login_attempts = random.randint(8, 15)  # High attempts
        failed_logins = random.randint(5, login_attempts)  # Many failures
        session_duration = random.choice([
            random.uniform(5, 29),      # Very short sessions
            random.uniform(7201, 20000) # Very long sessions
        ])
        encryption_used = 'DES'  # Weaker encryption
        ip_reputation_score = round(random.uniform(0.1, 0.4), 3)  # Bad reputation
        browser_type = 'Unknown'  # Uncommon browser
        unusual_time_access = 1   # Unusual hours
        
    else:
        # 🔧 NORMAL PATTERN (98% of traffic)
        network_packet_size = random.randint(500, 1500)
        protocol_type = random.choice(ALLOWED_PROTOCOLS)
        login_attempts = random.randint(1, 3)  # Normal attempts
        failed_logins = random.randint(0, 1)   # Rare failures
        session_duration = round(random.uniform(300.0, 3600.0), 2)  # 5min-1hour
        encryption_used = 'AES'  # Strong encryption
        ip_reputation_score = round(random.uniform(0.7, 1.0), 3)  # Good reputation
        browser_type = normalize_browser(random.choice(['Chrome','Firefox','Safari','Edge']))
        unusual_time_access = 0   # Normal hours

    timestamp = int(time.time())

    return (client_id, network_packet_size, protocol_type, login_attempts, session_duration,
            encryption_used, ip_reputation_score, failed_logins, browser_type, unusual_time_access, timestamp)

def insert_dummy(cursor, conn, data):
    cursor.execute(f"""
        INSERT INTO {TABLE_NAME} 
        (client_id, network_packet_size, protocol_type, login_attempts, session_duration,
         encryption_used, ip_reputation_score, failed_logins, browser_type, unusual_time_access, timestamp)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)""", data)
    conn.commit()

def dummy_loop():
    conn, cursor = init_db()
    print("🔄 REALISTIC dummy data generator started (20s intervals)")
    print("📊 Traffic: 98% Normal vs 2% Suspicious")
    while True:
        data = generate_dummy()
        insert_dummy(cursor, conn, data)
        time.sleep(20)

# -----------------------------
# Fetch new DB records
# -----------------------------
def fetch_new_records(limit=100):
    global last_seen_db_id
    try:
        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()
        cur.execute(f"""
            SELECT id, client_id, network_packet_size, protocol_type, login_attempts, session_duration,
                   encryption_used, ip_reputation_score, failed_logins, browser_type, unusual_time_access
            FROM {TABLE_NAME}
            WHERE id > ?
            ORDER BY id ASC
            LIMIT ?""", (last_seen_db_id, limit))
        rows = cur.fetchall()
        conn.close()
        if rows:
            last_seen_db_id = rows[-1][0]
        return rows
    except Exception as e:
        print("DB fetch error:", e)
        return []

# -----------------------------
# Prepare payload for API
# -----------------------------
def prepare_ml_payload(row):
    return {
        "client_id": row[1],
        "network_packet_size": int(row[2]),
        "protocol_type": row[3],
        "login_attempts": int(row[4]),
        "session_duration": float(row[5]),
        "encryption_used": row[6],
        "ip_reputation_score": float(row[7]),
        "failed_logins": int(row[8]),
        "browser_type": row[9],
        "unusual_time_access": int(row[10])
    }

# -----------------------------
# Send SINGLE event to FastAPI + alert - WITH BETTER FILTERING
# -----------------------------
def send_single_to_ml(payload):
    """Send only ONE event to ML and check for alerts"""
    headers = {"Content-Type": "application/json", "x-api-key": API_KEY}

    try:
        client_id = payload["client_id"]
        current_time = time.time()
        
        # 🔧 STRICTER: Cooldown check
        if current_time - last_alert_time.get(client_id, 0) < ALERT_COOLDOWN:
            print(f"⏳ Alert cooldown active for {client_id}, skipping...")
            return
        
        r = requests.post(FASTAPI_URL, json=payload, headers=headers, timeout=60)
        resp_json = r.json() if r.headers.get("Content-Type") == "application/json" else r.text

        # 🔧 STRICTER: Only alert if HIGH confidence + actual malicious prediction
        if (resp_json.get("alert") and 
            resp_json.get("probability", 0) > PREDICTION_THRESHOLD and
            resp_json.get("prediction") == 1):
            
            title = f"SECURITY ALERT! Client {resp_json.get('client_id')}"
            message = f"{resp_json.get('message')} | Confidence: {resp_json.get('probability', 0)*100:.1f}%"
            
            # Update last alert time
            last_alert_time[client_id] = current_time
            
            threading.Thread(target=beep, args=(2,), daemon=True).start()  # Shorter beep
            alert_notify(title, message)

            gui_alert_queue.put({
                "title": title,
                "message": message,
                "client_id": resp_json.get("client_id"),
                "prediction": resp_json.get("prediction"),
                "probability": resp_json.get("probability")
            })
            
            print(f"🚨 HIGH CONFIDENCE ALERT: {message}")
        else:
            # Log normal events without alerting
            print(f"📊 Normal event: Client {client_id}, Prob: {resp_json.get('probability', 0)*100:.1f}%")

    except requests.exceptions.ConnectionError:
        print("🔌 ML server not ready...")
    except Exception as e:
        print(f"❌ Network error: {e}")

# -----------------------------
# Monitor loop - WITH BETTER LOGGING
# -----------------------------
def monitor_loop():
    print(f"🛡️ Enterprise Monitor Started")
    print(f"🎯 Confidence threshold: {PREDICTION_THRESHOLD*100}%")
    print(f"⏰ Check interval: {MONITOR_INTERVAL}s")
    print(f"❄️ Cooldown: {ALERT_COOLDOWN}s between alerts")
    print("=" * 50)
    
    while True:
        rows = fetch_new_records()
        
        if not rows:
            time.sleep(MONITOR_INTERVAL)
            continue

        print(f"📥 Processing {len(rows)} new events...")
        
        for row in rows:
            payload = prepare_ml_payload(row)
            
            # Log what we're analyzing
            status = "🚨 SUSPICIOUS" if (payload['failed_logins'] > 2 or 
                                       payload['unusual_time_access'] == 1 or
                                       payload['ip_reputation_score'] < 0.5) else "✅ NORMAL"
            
            print(f"{status} - Client: {payload['client_id']}, "
                  f"Logins: {payload['login_attempts']}({payload['failed_logins']} failed), "
                  f"IP Rep: {payload['ip_reputation_score']}")
            
            # Send SINGLE event to ML for prediction
            threading.Thread(target=send_single_to_ml, args=(payload,), daemon=True).start()

        time.sleep(MONITOR_INTERVAL)

# -----------------------------
# GUI Integration Function
# -----------------------------
def start_fetch_and_send():
    """Start all monitoring threads - called by GUI"""
    threading.Thread(target=dummy_loop, daemon=True).start()
    threading.Thread(target=monitor_loop, daemon=True).start()
    print("✅ Enterprise security monitoring started!")
    print("💡 Expect 1-2 meaningful alerts per hour (not spam)")

# -----------------------------
# Main
# -----------------------------
if __name__ == "__main__":
    import threading
    threading.Thread(target=dummy_loop, daemon=True).start()
    threading.Thread(target=monitor_loop, daemon=True).start()
    app.run(host="0.0.0.0", port=5000, debug=True)
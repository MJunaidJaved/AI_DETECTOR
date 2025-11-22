from flask import Flask, render_template_string
import sqlite3
import random
import threading
import time
import webbrowser
import queue
import logging

# Setup logging to see what's happening
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

app = Flask(__name__)
DB_NAME = "safar_travel.db"

# Global alert queue - MUST MATCH fetch_and_send.py
gui_alert_queue = queue.Queue()

# ADD THESE IMPORTS - they won't break anything if files don't exist yet
try:
    import fetch_and_send
    FETCH_AND_SEND_AVAILABLE = True
    logging.info("✅ fetch_and_send.py imported successfully")
except ImportError as e:
    FETCH_AND_SEND_AVAILABLE = False
    logging.warning(f"❌ fetch_and_send.py not found: {e}")

# Batman-themed professional HTML template with AUTO-REFRESH AND ALERTS
HTML_PAGE = """
<!DOCTYPE html>
<html lang="ur">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dark Knight Travels - Premium Adventure Solutions</title>
    <meta http-equiv="refresh" content="5">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }

        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
            color: #f0f0f0;
            min-height: 100vh;
        }

        /* Alert Section - NEW */
        .alert-section {
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 9999;
            max-width: 400px;
        }

        .alert-card {
            background: linear-gradient(135deg, #8B0000 0%, #B22222 100%);
            color: white;
            padding: 20px;
            margin-bottom: 15px;
            border-radius: 10px;
            border-left: 5px solid #FFD700;
            box-shadow: 0 8px 32px rgba(255, 0, 0, 0.4);
            animation: slideInRight 0.5s ease-out;
        }

        @keyframes slideInRight {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }

        .alert-title {
            font-size: 1.3em;
            font-weight: bold;
            color: #FFD700;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .alert-message {
            font-size: 1em;
            line-height: 1.4;
            margin-bottom: 8px;
        }

        .alert-prediction {
            font-size: 0.9em;
            color: #FFA07A;
            font-style: italic;
        }

        .alert-close {
            position: absolute;
            top: 10px;
            right: 15px;
            background: none;
            border: none;
            color: white;
            font-size: 1.2em;
            cursor: pointer;
        }

        .debug-info {
            position: fixed;
            bottom: 10px;
            left: 10px;
            background: rgba(0, 0, 0, 0.8);
            color: #00ff00;
            padding: 10px;
            border-radius: 5px;
            font-size: 12px;
            z-index: 10000;
        }

        /* Rest of your existing CSS remains exactly the same */
        header { 
            background: linear-gradient(180deg, #000000 0%, #1a1a1a 100%);
            color: #ffd700;
            padding: 40px 0;
            text-align: center;
            box-shadow: 0 8px 32px rgba(255, 215, 0, 0.3);
            border-bottom: 3px solid #ffd700;
            position: relative;
            overflow: hidden;
        }

        header::before {
            content: '🦇';
            position: absolute;
            font-size: 120px;
            opacity: 0.1;
            right: 10%;
            top: 50%;
            transform: translateY(-50%);
            animation: float 6s ease-in-out infinite;
        }

        @keyframes float {
            0%, 100% { transform: translateY(-50%); }
            50% { transform: translateY(-40%); }
        }

        header h1 { 
            font-size: 3em;
            font-weight: 900;
            text-transform: uppercase;
            letter-spacing: 4px;
            text-shadow: 0 0 20px rgba(255, 215, 0, 0.5),
                         0 0 40px rgba(255, 215, 0, 0.3);
            margin-bottom: 10px;
            animation: glow 2s ease-in-out infinite alternate;
        }

        @keyframes glow {
            from { text-shadow: 0 0 20px rgba(255, 215, 0, 0.5), 0 0 40px rgba(255, 215, 0, 0.3); }
            to { text-shadow: 0 0 30px rgba(255, 215, 0, 0.8), 0 0 60px rgba(255, 215, 0, 0.5); }
        }

        header p { 
            font-size: 1.2em;
            letter-spacing: 2px;
            color: #b8860b;
        }

        .live-indicator {
            position: absolute;
            top: 20px;
            right: 30px;
            background: rgba(255, 0, 0, 0.2);
            padding: 10px 20px;
            border-radius: 25px;
            border: 2px solid #ff0000;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .live-dot {
            width: 12px;
            height: 12px;
            background: #ff0000;
            border-radius: 50%;
            animation: pulse 1.5s ease-in-out infinite;
        }

        @keyframes pulse {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.5; transform: scale(1.2); }
        }

        nav { 
            background: #000000;
            text-align: center;
            padding: 0;
            box-shadow: 0 4px 16px rgba(0,0,0,0.5);
            position: sticky;
            top: 0;
            z-index: 1000;
        }

        nav a { 
            display: inline-block;
            color: #ffd700;
            padding: 18px 30px;
            text-decoration: none;
            font-size: 1.1em;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
            transition: all 0.3s ease;
            border-bottom: 3px solid transparent;
        }

        nav a:hover { 
            background: #1a1a1a;
            color: #fff;
            border-bottom: 3px solid #ffd700;
            transform: translateY(-2px);
        }

        .container { 
            max-width: 1400px;
            margin: 40px auto;
            padding: 0 30px;
        }

        .stats-section {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 50px;
        }

        .stat-card {
            background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
            padding: 30px;
            border-radius: 15px;
            text-align: center;
            border: 2px solid #333;
            box-shadow: 0 8px 32px rgba(0,0,0,0.6);
            transition: all 0.3s ease;
        }

        .stat-card:hover {
            transform: translateY(-5px);
            border-color: #ffd700;
            box-shadow: 0 12px 40px rgba(255,215,0,0.3);
        }

        .stat-card h3 {
            color: #ffd700;
            font-size: 2.5em;
            margin-bottom: 10px;
            font-weight: 900;
        }

        .stat-card p {
            color: #cccccc;
            font-size: 1.1em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .welcome-section { 
            text-align: center;
            padding: 60px 40px;
            background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.6),
                        inset 0 0 60px rgba(255,215,0,0.05);
            margin-bottom: 50px;
            border: 2px solid #333;
            position: relative;
        }

        .welcome-section::after {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, transparent, #ffd700, transparent);
        }

        .welcome-section h2 {
            font-size: 2.5em;
            color: #ffd700;
            margin-bottom: 20px;
            text-transform: uppercase;
            letter-spacing: 3px;
            text-shadow: 0 0 10px rgba(255, 215, 0, 0.5);
        }

        .welcome-section p {
            font-size: 1.2em;
            line-height: 1.8;
            color: #cccccc;
            max-width: 800px;
            margin: 0 auto;
        }

        #tours { 
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 30px;
            margin-bottom: 60px;
        }

        .tour-card { 
            background: linear-gradient(145deg, #1a1a1a 0%, #2d2d2d 100%);
            border: 2px solid #333;
            border-radius: 15px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.6),
                        0 0 0 1px rgba(255,215,0,0.1);
            padding: 30px;
            transition: all 0.4s ease;
            position: relative;
            overflow: hidden;
        }

        .tour-card::before {
            content: '🦇';
            position: absolute;
            top: 10px;
            right: 10px;
            font-size: 50px;
            opacity: 0.1;
            transition: all 0.4s ease;
        }

        .tour-card:hover {
            transform: translateY(-15px) scale(1.02);
            box-shadow: 0 20px 60px rgba(255,215,0,0.3),
                        0 0 40px rgba(255,215,0,0.2);
            border-color: #ffd700;
        }

        .tour-card:hover::before {
            transform: scale(1.3) rotate(15deg);
            opacity: 0.2;
        }

        .tour-card h3 { 
            color: #ffd700;
            font-size: 1.8em;
            margin-bottom: 15px;
            padding-bottom: 15px;
            border-bottom: 2px solid #ffd700;
            text-transform: uppercase;
            letter-spacing: 2px;
        }

        .tour-card p { 
            font-size: 1.05em;
            line-height: 1.8;
            color: #cccccc;
            margin: 10px 0;
        }

        .tour-card p b {
            color: #ffd700;
        }

        .tour-card .price { 
            font-size: 1.5em;
            font-weight: 900;
            color: #ffd700;
            margin-top: 20px;
            text-align: right;
            text-shadow: 0 0 10px rgba(255,215,0,0.5);
            padding-top: 15px;
            border-top: 1px solid #333;
        }

        #bookings {
            background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
            padding: 40px;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.6);
            border: 2px solid #333;
        }

        #bookings h2 {
            color: #ffd700;
            font-size: 2.5em;
            margin-bottom: 30px;
            text-align: center;
            text-transform: uppercase;
            letter-spacing: 3px;
            text-shadow: 0 0 10px rgba(255, 215, 0, 0.5);
        }

        .table-wrapper {
            overflow-x: auto;
        }

        table { 
            width: 100%;
            border-collapse: collapse;
            background: #0a0a0a;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 4px 20px rgba(0,0,0,0.5);
        }

        th, td { 
            border: 1px solid #333;
            padding: 15px;
            text-align: center;
        }

        th { 
            background: linear-gradient(135deg, #000000 0%, #1a1a1a 100%);
            color: #ffd700;
            font-size: 1.1em;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1px;
            border-bottom: 2px solid #ffd700;
        }

        td {
            color: #e0e0e0;
            font-size: 1em;
        }

        tr:nth-child(even) { 
            background: #1a1a1a;
        }

        tr:hover { 
            background: #2d2d2d;
            transform: scale(1.01);
            box-shadow: 0 4px 12px rgba(255,215,0,0.2);
        }

        .status-badge {
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.9em;
        }

        .status-confirmed {
            background: rgba(0, 255, 0, 0.2);
            color: #00ff00;
            border: 1px solid #00ff00;
        }

        .status-pending {
            background: rgba(255, 165, 0, 0.2);
            color: #ffa500;
            border: 1px solid #ffa500;
        }

        footer { 
            background: linear-gradient(180deg, #000000 0%, #0a0a0a 100%);
            color: #ffd700;
            text-align: center;
            padding: 30px 0;
            margin-top: 60px;
            box-shadow: 0 -4px 20px rgba(0,0,0,0.5);
            border-top: 3px solid #ffd700;
        }

        footer p {
            font-size: 1.1em;
            letter-spacing: 1px;
        }

        ::-webkit-scrollbar {
            width: 12px;
            height: 12px;
        }

        ::-webkit-scrollbar-track {
            background: #0a0a0a;
        }

        ::-webkit-scrollbar-thumb {
            background: #ffd700;
            border-radius: 6px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: #ffed4e;
        }
    </style>
</head>
<body>
    <!-- Alert Section - NEW -->
    <div class="alert-section" id="alertSection"></div>

    <!-- Debug Info -->
    <div class="debug-info" id="debugInfo">
        Alerts: <span id="alertCount">0</span> | 
        Last Check: <span id="lastCheck">Never</span> |
        Status: <span id="status">Waiting...</span>
    </div>

    <header>
        <div class="live-indicator">
            <div class="live-dot"></div>
            <span>LIVE</span>
        </div>
        <h1>🦇 Dark Knight Travels</h1>
        <p>Elite Adventure Solutions - Your Destination, Our Mission</p>
    </header>

    <nav>
        <a href="#home">Home</a>
        <a href="#tours">Premium Tours</a>
        <a href="#bookings">Live Bookings</a>
        <a href="#contact">Contact</a>
    </nav>

    <div class="container">
        <!-- Stats Section -->
        <div class="stats-section">
            <div class="stat-card">
                <h3>{{ tour_count }}</h3>
                <p>Active Tours</p>
            </div>
            <div class="stat-card">
                <h3>{{ booking_count }}</h3>
                <p>Total Bookings</p>
            </div>
            <div class="stat-card">
                <h3>{{ confirmed_count }}</h3>
                <p>Confirmed</p>
            </div>
            <div class="stat-card">
                <h3>Rs. {{ "{:,}".format(total_revenue) }}</h3>
                <p>Total Revenue</p>
            </div>
        </div>

        <section class="welcome-section" id="home">
            <h2>Welcome to Dark Knight Travels</h2>
            <p>Hum Pakistan ke khubsurat ilaqon ke behtareen tours munasib qeemat par faraham karten hain. 
            Professional service, unforgettable experiences, aur complete safety ki guarantee ke saath.</p>
        </section>

        <section id="tours">
            {% for tour in tours %}
            <div class="tour-card">
                <h3>{{ tour[1] }}</h3>
                <p>{{ tour[2] }}</p>
                <p><b>Duration:</b> {{ tour[3] }} Din / {{ tour[3]-1 }} Raatein</p>
                <p class="price">Rs. {{ "{:,}".format(tour[4]) }} /-</p>
            </div>
            {% endfor %}
        </section>

        <section id="bookings">
            <h2>🔴 Live Booking Dashboard</h2>
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Name</th>
                            <th>Destination</th>
                            <th>Days</th>
                            <th>Price</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for row in bookings %}
                        <tr>
                            <td>{{ row[0] }}</td>
                            <td>{{ row[1] }}</td>
                            <td>{{ row[2] }}</td>
                            <td>{{ row[3] }}</td>
                            <td>Rs. {{ "{:,}".format(row[4]) }}</td>
                            <td>
                                {% if row[5] == 1 %}
                                <span class="status-badge status-confirmed">✓ Confirmed</span>
                                {% else %}
                                <span class="status-badge status-pending">⏳ Pending</span>
                                {% endif %}
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </section>
    </div>

    <footer>
        <p>🦇 &copy; 2025 Dark Knight Travels - Elite Adventure Solutions. All Rights Reserved.</p>
    </footer>

    <script>
        let alertCounter = 0;
        
        function showAlert(alertData) {
            const alertSection = document.getElementById('alertSection');
            const alertId = 'alert-' + Date.now();
            alertCounter++;
            
            const alertHTML = `
                <div class="alert-card" id="${alertId}">
                    <button class="alert-close" onclick="document.getElementById('${alertId}').remove(); updateDebugInfo();">×</button>
                    <div class="alert-title">
                        ⚠️ ${alertData.title}
                    </div>
                    <div class="alert-message">${alertData.message}</div>
                    <div class="alert-prediction">Prediction: ${alertData.prediction} | Probability: ${(alertData.probability * 100).toFixed(1)}%</div>
                </div>
            `;
            
            alertSection.insertAdjacentHTML('afterbegin', alertHTML);
            updateDebugInfo();
            
            // Auto-remove after 10 seconds
            setTimeout(() => {
                const alertElement = document.getElementById(alertId);
                if (alertElement) {
                    alertElement.remove();
                    updateDebugInfo();
                }
            }, 10000);
        }

        function updateDebugInfo() {
            const alertElements = document.querySelectorAll('.alert-card');
            document.getElementById('alertCount').textContent = alertElements.length;
            document.getElementById('lastCheck').textContent = new Date().toLocaleTimeString();
            document.getElementById('status').textContent = 'Active';
        }

        // Check for new alerts every 2 seconds
        function checkForAlerts() {
            fetch('/get_alerts')
                .then(response => response.json())
                .then(alerts => {
                    if (alerts && alerts.alerts && alerts.alerts.length > 0) {
                        console.log('Received alerts:', alerts.alerts);
                        alerts.alerts.forEach(alert => {
                            showAlert(alert);
                        });
                    }
                    updateDebugInfo();
                })
                .catch(error => {
                    console.error('Error fetching alerts:', error);
                    document.getElementById('status').textContent = 'Error: ' + error.message;
                });
            
            setTimeout(checkForAlerts, 2000);
        }

        // Test function to manually add alerts
        function testAlert() {
            showAlert({
                title: "TEST ALERT! Client client_007",
                message: "Suspicious activity detected | This is a test",
                prediction: "MALICIOUS", 
                probability: 0.92
            });
        }

        // Start checking for alerts when page loads
        document.addEventListener('DOMContentLoaded', function() {
            console.log('Alert system started...');
            // Uncomment below to test alerts immediately
            // testAlert();
            setTimeout(checkForAlerts, 1000);
        });
    </script>
</body>
</html>
"""

# Step 1: Database setup
def create_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS tours (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            description TEXT,
            days INTEGER,
            price REAL
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            destination TEXT,
            days INTEGER,
            price REAL,
            booked INTEGER
        )
    ''')
    conn.commit()
    conn.close()


def insert_sample_tours():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM tours")
    if c.fetchone()[0] == 0:
        sample_tours = [
            ("Shogran & Kaghan Tour", "Naran, Kaghan, aur Shogran ki dilkash wadiyon ki sair.", 5, 25000),
            ("Hunza Valley Adventure", "Gilgit-Baltistan ki Hunza ki sair.", 8, 45000),
            ("Swat Valley Weekend", "Swat ki wadiyon ka weekend trip.", 3, 18000)
        ]
        c.executemany("INSERT INTO tours VALUES (NULL,?,?,?,?)", sample_tours)
        conn.commit()
    conn.close()


# Step 2: Background thread to insert random bookings
def generate_random_bookings():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    c = conn.cursor()
    names = ["Ali", "Sara", "John", "Ayesha", "Mike", "Zara"]
    while True:
        c.execute("SELECT name, days, price FROM tours ORDER BY RANDOM() LIMIT 1")
        tour = c.fetchone()
        if tour:
            data = (
                random.choice(names),
                tour[0],
                tour[1],
                tour[2],
                random.randint(0, 1)
            )
            c.execute("INSERT INTO bookings VALUES (NULL,?,?,?,?,?)", data)
            conn.commit()
        time.sleep(5)


# Step 3: Alert processing function - FIXED
def process_alerts():
    """Move alerts from queue to a list for the web interface"""
    alerts = []
    
    # FIRST: Check our local queue (from fetch_and_send)
    local_alerts = 0
    while not gui_alert_queue.empty():
        try:
            alert = gui_alert_queue.get_nowait()
            alerts.append(alert)
            local_alerts += 1
            logging.debug(f"Found alert in local queue: {alert}")
        except queue.Empty:
            break
    
    # SECOND: If fetch_and_send is available, check its queue too
    external_alerts = 0
    if FETCH_AND_SEND_AVAILABLE:
        try:
            while not fetch_and_send.gui_alert_queue.empty():
                alert = fetch_and_send.gui_alert_queue.get_nowait()
                alerts.append(alert)
                external_alerts += 1
                logging.debug(f"Found alert in external queue: {alert}")
        except Exception as e:
            logging.error(f"Error reading external queue: {e}")
    
    if local_alerts > 0 or external_alerts > 0:
        logging.info(f"Processed {local_alerts} local + {external_alerts} external alerts = {len(alerts)} total")
            
    return alerts


# Global list to store recent alerts
recent_alerts = []

# Step 4: Flask routes
@app.route('/')
def index():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # Get tours
    c.execute("SELECT * FROM tours")
    tours = c.fetchall()

    # Get bookings
    c.execute("SELECT * FROM bookings ORDER BY id DESC LIMIT 20")
    bookings = c.fetchall()

    # Get statistics
    c.execute("SELECT COUNT(*) FROM tours")
    tour_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM bookings")
    booking_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM bookings WHERE booked = 1")
    confirmed_count = c.fetchone()[0]

    c.execute("SELECT SUM(price) FROM bookings WHERE booked = 1")
    total_revenue = c.fetchone()[0] or 0

    conn.close()

    return render_template_string(
        HTML_PAGE,
        tours=tours,
        bookings=bookings,
        tour_count=tour_count,
        booking_count=booking_count,
        confirmed_count=confirmed_count,
        total_revenue=int(total_revenue)
    )


@app.route('/get_alerts')  # NEW ROUTE
def get_alerts():
    """API endpoint for JavaScript to fetch new alerts"""
    global recent_alerts
    
    # Process new alerts from queue
    new_alerts = process_alerts()
    if new_alerts:
        recent_alerts.extend(new_alerts)
        # Keep only last 10 alerts to prevent memory issues
        recent_alerts = recent_alerts[-10:]
        logging.info(f"Sending {len(new_alerts)} new alerts to client (total: {len(recent_alerts)})")
    
    return {'alerts': recent_alerts}


@app.route('/test_alert')  # DEBUG ROUTE
def test_alert():
    """Manually test the alert system"""
    test_alert_data = {
        "title": "TEST ALERT! Client client_007",
        "message": "Manual test - Suspicious activity detected", 
        "prediction": "MALICIOUS",
        "probability": 0.95,
        "client_id": "client_007"
    }
    gui_alert_queue.put(test_alert_data)
    return {"status": "Test alert queued", "alert": test_alert_data}


# Step 5: Run app
if __name__ == "__main__":
    create_db()
    insert_sample_tours()
    
    # Start background threads
    threading.Thread(target=generate_random_bookings, daemon=True).start()
    
    # AUTO-START fetch_and_send if available
    if FETCH_AND_SEND_AVAILABLE:
        try:
            # Check if start_fetch_and_send function exists
            if hasattr(fetch_and_send, 'start_fetch_and_send'):
                fetch_and_send.start_fetch_and_send()
                logging.info("✅ fetch_and_send.py started automatically!")
            else:
                logging.warning("❌ fetch_and_send.py doesn't have start_fetch_and_send() function")
                logging.info("📋 Add this to fetch_and_send.py:")
                logging.info("""
def start_fetch_and_send():
    threading.Thread(target=dummy_loop, daemon=True).start()
    threading.Thread(target=monitor_loop, daemon=True).start()
    print("✅ fetch_and_send monitoring started!")
""")
        except Exception as e:
            logging.error(f"❌ Could not start fetch_and_send: {e}")
    else:
        logging.warning("📋 fetch_and_send.py not found - running without ML monitoring")
        logging.info("💡 To test alerts, visit: http://127.0.0.1:5000/test_alert")
    
    webbrowser.open("http://127.0.0.1:5000/")
    app.run(debug=False, port=5000)
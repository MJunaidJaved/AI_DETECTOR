# Client Site - Event Simulator

A client web application that simulates continuous user activity, stores events in a local PostgreSQL database, and forwards each event to the main prediction API.

## Architecture

- **Backend**: Node.js/Express on port **4000**
- **Frontend**: React + Vite on port **5174**
- **Database**: PostgreSQL (`client_site_db`)
- **Main API**: Forwards to `http://localhost:5000/api/predict`

## Project Structure

```
client_site/
├── backend/                 # Node.js/Express backend
│   ├── config/            # Database configuration
│   ├── controllers/       # Route controllers
│   ├── jobs/              # Background jobs (simulator)
│   ├── routes/            # API routes
│   ├── server.js          # Main server file
│   └── package.json
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Page components
│   │   └── main.jsx       # Entry point
│   ├── public/
│   └── package.json
└── README.md
```

## Setup Instructions

### 1. Database Setup

Ensure PostgreSQL is running and create the database:

```sql
CREATE DATABASE client_site_db;
```

The database schema will be automatically created when the backend starts.

### 2. Backend Setup

```bash
cd client_site/backend
npm install
```

Create a `.env` file:

```env
PORT=4000
DATABASE_URL=postgresql://postgres:1234@localhost:5432/client_site_db
MAIN_API_URL=http://localhost:5000/api/predict
MAIN_API_KEY=ec73c2bcfcc0b927668e75fde5a8ace9aa9073e020e8cad1b9a1d43a58e897de
SIMULATOR_INTERVAL_MS=5000
CLIENT_API_URL=http://localhost:4000/api/events
```

Start the backend:

```bash
npm run dev
```

Backend will run on http://localhost:4000

### 3. Frontend Setup

```bash
cd client_site/frontend
npm install
```

Start the frontend:

```bash
npm run dev
```

Frontend will run on http://localhost:5174

## API Endpoints

### Events

- `POST /api/events` - Create new event (stores in DB and forwards to main API)
- `GET /api/events/recent?limit=50` - Get recent events

### Simulator Control

- `POST /api/sim/start` - Start the background event simulator
- `POST /api/sim/stop` - Stop the simulator
- `GET /api/sim/status` - Get simulator status

## Event Format

Events must match the following structure:

```json
{
  "network_packet_size": 1024,
  "protocol_type": "TCP",
  "login_attempts": 3,
  "session_duration": 120.5,
  "encryption_used": "AES",
  "ip_reputation_score": 0.85,
  "failed_logins": 1,
  "browser_type": "Chrome",
  "unusual_time_access": 0
}
```

## Database Schema

### `client_events` table

- `id` - Primary key
- `timestamp` - Event timestamp
- `payload` - JSONB event data
- `forwarded` - Boolean indicating if forwarded to main API
- `forward_status` - HTTP status code from main API
- `forward_response` - JSONB response from main API

### `simulator_status` table

- `id` - Primary key
- `running` - Boolean indicating if simulator is running
- `started_at` - Timestamp when simulator started

## Usage

1. **Start the main backend** (port 5000) - Ensure it's running before starting the client site
2. **Start the client backend** (port 4000)
3. **Start the client frontend** (port 5174)
4. **Open the frontend** at http://localhost:5174
5. **Click "Start Simulator"** to begin generating events
6. **View events** in the Recent Events section

## Features

- ✅ Real-time event simulation
- ✅ Automatic forwarding to main prediction API
- ✅ Event storage in PostgreSQL
- ✅ Web UI for simulator control
- ✅ Event history viewing
- ✅ API key display and copying

## Port Summary

- **Original React site**: 3000 (unchanged)
- **Original backend**: 5000 (unchanged)
- **Client backend**: 4000
- **Client frontend**: 5174
- **PostgreSQL**: 5432

## Troubleshooting

### Database Connection Error

- Ensure PostgreSQL is running
- Verify database `client_site_db` exists
- Check credentials in `.env` file

### Main API Connection Error

- Ensure the main backend (port 5000) is running
- Verify the API key is correct
- Check `MAIN_API_URL` in `.env`

### Simulator Not Starting

- Check backend logs for errors
- Verify database connection
- Ensure main API is accessible




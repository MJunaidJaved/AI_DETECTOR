# Complete Setup and Run Guide

This guide will help you set up and run the entire Digital Axis Full-Stack project including the new client site.

## Prerequisites

Before starting, ensure you have:

1. **Node.js** (v16 or higher) - [Download](https://nodejs.org/)
2. **Python** (v3.8 or higher) - [Download](https://www.python.org/downloads/)
3. **PostgreSQL** (v12 or higher) - [Download](https://www.postgresql.org/download/)
4. **npm** (comes with Node.js)

## Step 1: Verify Prerequisites

Open PowerShell or Command Prompt and verify:

```powershell
node --version
npm --version
python --version
psql --version
```

If any command fails, add them to your system PATH or install them.

## Step 2: Start PostgreSQL

Make sure PostgreSQL is running on port 5432 with:
- User: `postgres`
- Password: `1234`

## Step 3: Create Databases

Open pgAdmin or psql and run:

```sql
CREATE DATABASE digitalaxis_db;
CREATE DATABASE client_site_db;
```

Or use psql command line:
```powershell
psql -U postgres -c "CREATE DATABASE digitalaxis_db;"
psql -U postgres -c "CREATE DATABASE client_site_db;"
```

## Step 4: Setup Main Backend (Port 5000)

```powershell
cd Digital_Axis_FullStack\backend
npm install
```

Create `.env` file in `backend/` folder:
```env
PORT=5000
JWT_SECRET=your_secret_key_here_change_this
DATABASE_URL=postgresql://postgres:1234@localhost:5432/digitalaxis_db
```

Setup database schema:
```powershell
npm run setup-full-schema
```

## Step 5: Setup Model Service (Port 8000)

```powershell
cd Digital_Axis_FullStack\model_service
pip install -r requirements.txt
```

Ensure `model/pipe.pkl` exists in the `model_service/model/` folder.

## Step 6: Setup Main Frontend (Port 3000)

```powershell
cd Digital_Axis_FullStack\Digital_Axis_AI_Attack_Detector_Website
npm install
```

## Step 7: Setup Client Site Backend (Port 4000)

```powershell
cd Digital_Axis_FullStack\client_site\backend
npm install
```

Create `.env` file in `client_site/backend/` folder:
```env
PORT=4000
DATABASE_URL=postgresql://postgres:1234@localhost:5432/client_site_db
MAIN_API_URL=http://localhost:5000/api/predict
MAIN_API_KEY=ec73c2bcfcc0b927668e75fde5a8ace9aa9073e020e8cad1b9a1d43a58e897de
SIMULATOR_INTERVAL_MS=5000
CLIENT_API_URL=http://localhost:4000/api/events
```

## Step 8: Setup Client Site Frontend (Port 5174)

```powershell
cd Digital_Axis_FullStack\client_site\frontend
npm install
```

## Step 9: Running All Services

You need to run 5 services simultaneously. Open **5 separate terminal windows**:

### Terminal 1: Main Backend
```powershell
cd Digital_Axis_FullStack\backend
npm run dev
```
Should show: `Server running on http://localhost:5000`

### Terminal 2: Model Service
```powershell
cd Digital_Axis_FullStack\model_service
uvicorn app:app --reload --port 8000
```
Should show: `Uvicorn running on http://127.0.0.1:8000`

### Terminal 3: Main Frontend
```powershell
cd Digital_Axis_FullStack\Digital_Axis_AI_Attack_Detector_Website
npm start
```
Should open: `http://localhost:3000`

### Terminal 4: Client Site Backend
```powershell
cd Digital_Axis_FullStack\client_site\backend
npm run dev
```
Should show: `Client Site Backend running on http://localhost:4000`

### Terminal 5: Client Site Frontend
```powershell
cd Digital_Axis_FullStack\client_site\frontend
npm run dev
```
Should show: `Local: http://localhost:5174`

## Step 10: Verify Everything is Running

1. **Main Frontend**: Open http://localhost:3000
   - Should show the Digital Axis website
   - You can sign up/login and access the dashboard

2. **Client Site Frontend**: Open http://localhost:5174
   - Should show the Event Simulator interface
   - Click "Start Simulator" to begin generating events

3. **Check Backend APIs**:
   - Main Backend: http://localhost:5000 (should return JSON)
   - Client Backend: http://localhost:4000 (should return JSON)
   - Model Service: http://localhost:8000 (should return JSON)

## Port Summary

| Service | Port | URL |
|---------|------|-----|
| Main Backend | 5000 | http://localhost:5000 |
| Model Service | 8000 | http://localhost:8000 |
| Main Frontend | 3000 | http://localhost:3000 |
| Client Backend | 4000 | http://localhost:4000 |
| Client Frontend | 5174 | http://localhost:5174 |
| PostgreSQL | 5432 | localhost:5432 |

## Troubleshooting

### "Cannot find module" errors
- Run `npm install` in the specific folder
- Delete `node_modules` and `package-lock.json`, then run `npm install` again

### Database connection errors
- Verify PostgreSQL is running
- Check database credentials in `.env` files
- Ensure databases exist: `digitalaxis_db` and `client_site_db`

### Port already in use
- Stop the service using that port
- Or change the PORT in the `.env` file

### Model service errors
- Ensure `pipe.pkl` exists in `model_service/model/`
- Check Python version: `python --version` (should be 3.8+)
- Reinstall dependencies: `pip install -r requirements.txt`

## Quick Start Scripts

For convenience, you can create batch files to start services. See the `start-all.bat` file (if created).

## Testing the Client Site

1. Open http://localhost:5174
2. Click "Start Simulator"
3. Watch events being generated and forwarded to the main API
4. Check the "Recent Events" section to see stored events
5. Events are automatically forwarded to http://localhost:5000/api/predict

## Next Steps

- Use the main frontend (port 3000) to manage API keys and view dashboard
- Use the client site (port 5174) to simulate events and test the system
- All events are stored in PostgreSQL and can be viewed in both interfaces




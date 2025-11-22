# Quick Start Guide

## Prerequisites Check

First, verify you have these installed and in your PATH:
- Node.js (v16+)
- npm (comes with Node.js)
- Python (v3.8+)
- PostgreSQL (v12+)

## One-Time Setup

### 1. Create Databases

Open PostgreSQL (pgAdmin or psql) and run:
```sql
CREATE DATABASE digitalaxis_db;
CREATE DATABASE client_site_db;
```

### 2. Install All Dependencies

Run the setup script:
```powershell
.\setup-all.bat
```

Or manually:
```powershell
# Main Backend
cd backend
npm install
cd ..

# Model Service
cd model_service
pip install -r requirements.txt
cd ..

# Main Frontend
cd Digital_Axis_AI_Attack_Detector_Website
npm install
cd ..

# Client Backend
cd client_site\backend
npm install
cd ..\..

# Client Frontend
cd client_site\frontend
npm install
cd ..\..
```

### 3. Setup Main Backend Database Schema

```powershell
cd backend
npm run setup-full-schema
cd ..
```

### 4. Verify .env Files Exist

- `backend/.env` - Should have PORT, JWT_SECRET, DATABASE_URL
- `client_site/backend/.env` - Should have all client site config

## Running the Project

### Option 1: Use the Batch Script (Easiest)

Simply double-click or run:
```powershell
.\start-all.bat
```

This will open 5 separate terminal windows, one for each service.

### Option 2: Manual Start (5 Terminal Windows)

**Terminal 1 - Main Backend:**
```powershell
cd Digital_Axis_FullStack\backend
npm run dev
```

**Terminal 2 - Model Service:**
```powershell
cd Digital_Axis_FullStack\model_service
uvicorn app:app --reload --port 8000
```

**Terminal 3 - Main Frontend:**
```powershell
cd Digital_Axis_FullStack\Digital_Axis_AI_Attack_Detector_Website
npm start
```

**Terminal 4 - Client Backend:**
```powershell
cd Digital_Axis_FullStack\client_site\backend
npm run dev
```

**Terminal 5 - Client Frontend:**
```powershell
cd Digital_Axis_FullStack\client_site\frontend
npm run dev
```

## Verify Everything is Running

1. **Main Frontend**: http://localhost:3000
2. **Client Frontend**: http://localhost:5174
3. **Main Backend API**: http://localhost:5000
4. **Client Backend API**: http://localhost:4000
5. **Model Service**: http://localhost:8000

## Using the Client Site

1. Open http://localhost:5174
2. Click "Start Simulator" button
3. Watch events being generated and forwarded
4. View events in the "Recent Events" section

## Troubleshooting

### "node is not recognized"
- Install Node.js from https://nodejs.org/
- Restart your terminal after installation
- Or add Node.js to your system PATH

### "npm is not recognized"
- npm comes with Node.js, reinstall Node.js
- Or add npm to your system PATH

### "python is not recognized"
- Install Python from https://www.python.org/
- Check "Add Python to PATH" during installation
- Restart your terminal

### Database connection errors
- Ensure PostgreSQL is running
- Verify databases exist: `digitalaxis_db` and `client_site_db`
- Check credentials in `.env` files (user: postgres, password: 1234)

### Port already in use
- Stop the service using that port
- Or change PORT in the `.env` file

## Need Help?

See `SETUP_AND_RUN.md` for detailed instructions.




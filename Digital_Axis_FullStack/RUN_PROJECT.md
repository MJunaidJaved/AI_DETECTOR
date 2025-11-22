# How to Run the Project - Step by Step

## ⚡ Quick Start (If Everything is Installed)

1. **Double-click `start-all.bat`** - This will start all 5 services automatically

2. **Open your browser:**
   - Main site: http://localhost:3000
   - Client simulator: http://localhost:5174

## 📋 Detailed Steps

### Step 1: Check Prerequisites

Open PowerShell and check if you have:
```powershell
node --version    # Should show v16 or higher
npm --version     # Should show version number
python --version  # Should show Python 3.8+
```

**If any command fails:**
- **Node.js**: Download from https://nodejs.org/ and install
- **Python**: Download from https://www.python.org/ and install (check "Add to PATH")
- **PostgreSQL**: Should already be installed if you're using this project

### Step 2: Start PostgreSQL

Make sure PostgreSQL is running:
- Check Windows Services for "postgresql"
- Or start it manually from pgAdmin

### Step 3: Create Databases

Open **pgAdmin** or **psql** and run:

```sql
CREATE DATABASE digitalaxis_db;
CREATE DATABASE client_site_db;
```

**Or use psql command line:**
```powershell
psql -U postgres -c "CREATE DATABASE digitalaxis_db;"
psql -U postgres -c "CREATE DATABASE client_site_db;"
```

### Step 4: Install Dependencies (First Time Only)

**Option A: Use the batch script**
```powershell
cd "C:\Users\Hadia Computer\Desktop\project\Digital_Axis_FullStack"
.\setup-all.bat
```

**Option B: Manual installation**
```powershell
# Navigate to project root
cd "C:\Users\Hadia Computer\Desktop\project\Digital_Axis_FullStack"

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

### Step 5: Setup Database Schema

```powershell
cd "C:\Users\Hadia Computer\Desktop\project\Digital_Axis_FullStack\backend"
npm run setup-full-schema
```

### Step 6: Verify .env Files

Check that these files exist:
- ✅ `backend/.env` - Should have PORT, JWT_SECRET, DATABASE_URL
- ✅ `client_site/backend/.env` - Should have all client config

If they don't exist, they should be created automatically, or you can create them manually.

### Step 7: Start All Services

**Option A: Use Batch Script (Recommended)**
```powershell
cd "C:\Users\Hadia Computer\Desktop\project\Digital_Axis_FullStack"
.\start-all.bat
```

This opens 5 separate terminal windows automatically.

**Option B: Manual Start (5 Terminal Windows)**

Open 5 separate PowerShell/Command Prompt windows:

**Window 1 - Main Backend (Port 5000):**
```powershell
cd "C:\Users\Hadia Computer\Desktop\project\Digital_Axis_FullStack\backend"
npm run dev
```

**Window 2 - Model Service (Port 8000):**
```powershell
cd "C:\Users\Hadia Computer\Desktop\project\Digital_Axis_FullStack\model_service"
uvicorn app:app --reload --port 8000
```

**Window 3 - Main Frontend (Port 3000):**
```powershell
cd "C:\Users\Hadia Computer\Desktop\project\Digital_Axis_FullStack\Digital_Axis_AI_Attack_Detector_Website"
npm start
```

**Window 4 - Client Backend (Port 4000):**
```powershell
cd "C:\Users\Hadia Computer\Desktop\project\Digital_Axis_FullStack\client_site\backend"
npm run dev
```

**Window 5 - Client Frontend (Port 5174):**
```powershell
cd "C:\Users\Hadia Computer\Desktop\project\Digital_Axis_FullStack\client_site\frontend"
npm run dev
```

### Step 8: Verify Everything is Running

Check these URLs in your browser:

1. ✅ **Main Frontend**: http://localhost:3000
   - Should show the Digital Axis website
   - You can sign up/login

2. ✅ **Client Frontend**: http://localhost:5174
   - Should show the Event Simulator interface
   - Click "Start Simulator" to begin

3. ✅ **Main Backend API**: http://localhost:5000
   - Should return: `{"message":"API is running!"}`

4. ✅ **Client Backend API**: http://localhost:4000
   - Should return: `{"message":"Client Site Backend API","status":"running","port":4000}`

5. ✅ **Model Service**: http://localhost:8000
   - Should return JSON with model status

## 🎯 Using the Client Site Simulator

1. Open http://localhost:5174
2. Click the **"Start Simulator"** button
3. Watch events being generated every 5 seconds
4. Events are automatically:
   - Stored in PostgreSQL (`client_site_db`)
   - Forwarded to main API (http://localhost:5000/api/predict)
5. View events in the **"Recent Events"** section
6. Click on any event to see full details

## 🛑 Stopping Services

To stop all services:
- Close all 5 terminal windows
- Or press `Ctrl+C` in each terminal window

## 📊 Port Summary

| Service | Port | URL |
|---------|------|-----|
| Main Backend | 5000 | http://localhost:5000 |
| Model Service | 8000 | http://localhost:8000 |
| Main Frontend | 3000 | http://localhost:3000 |
| Client Backend | 4000 | http://localhost:4000 |
| Client Frontend | 5174 | http://localhost:5174 |
| PostgreSQL | 5432 | localhost:5432 |

## ❗ Common Issues

### "node is not recognized"
- **Solution**: Install Node.js from https://nodejs.org/
- After installation, restart your terminal
- Verify with: `node --version`

### "npm is not recognized"
- **Solution**: npm comes with Node.js, reinstall Node.js
- Or add npm to your system PATH

### "python is not recognized"
- **Solution**: Install Python from https://www.python.org/
- **Important**: Check "Add Python to PATH" during installation
- Restart terminal after installation

### Database connection errors
- **Solution**: 
  - Ensure PostgreSQL is running
  - Verify databases exist: `digitalaxis_db` and `client_site_db`
  - Check credentials in `.env` files (user: postgres, password: 1234)

### Port already in use
- **Solution**: 
  - Find and stop the process using that port
  - Or change PORT in the `.env` file

### "Cannot find module" errors
- **Solution**: 
  - Run `npm install` in that specific folder
  - Delete `node_modules` and `package-lock.json`, then run `npm install` again

## ✅ Success Checklist

- [ ] PostgreSQL is running
- [ ] Databases `digitalaxis_db` and `client_site_db` exist
- [ ] All dependencies installed (`npm install` and `pip install`)
- [ ] Database schema setup complete (`npm run setup-full-schema`)
- [ ] `.env` files exist in `backend/` and `client_site/backend/`
- [ ] All 5 services are running (check terminal windows)
- [ ] Main frontend accessible at http://localhost:3000
- [ ] Client frontend accessible at http://localhost:5174
- [ ] Can start simulator and see events being generated

## 🎉 You're All Set!

Once all services are running, you can:
- Use the main website (port 3000) for dashboard and API key management
- Use the client site (port 5174) to simulate events and test the system
- All events are stored in PostgreSQL and forwarded to the prediction API




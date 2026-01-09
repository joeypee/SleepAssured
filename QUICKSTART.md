# Quick Start Guide

## 🚀 Start the App (No Database Setup Required)

I've set up everything for you! Here's how to run it:

### Step 1: Start Backend

Open Terminal 1 and run:

```bash
cd /Users/joesmacbook/Desktop/SleepAssured
./start-backend.sh
```

Or manually:
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

**Note:** If you see a database connection error, we'll use SQLite instead (see below).

### Step 2: Start Frontend

Open Terminal 2 and run:

```bash
cd /Users/joesmacbook/Desktop/SleepAssured
./start-frontend.sh
```

Or manually:
```bash
cd frontend
npm run dev
```

### Step 3: Open Browser

Visit: **http://localhost:3000**

---

## 🔧 If You Get Database Errors

If the backend fails with a PostgreSQL connection error, we can use SQLite for local testing:

### Quick SQLite Fix

1. **Edit `backend/app/main.py`** and change:
   ```python
   from app.db.database import engine, Base
   ```
   to:
   ```python
   from app.db.database_sqlite import engine, Base
   ```

2. **Restart the backend server**

This will create a local SQLite database file (`sleepassured.db`) in the backend directory.

---

## ✅ Verify It's Working

1. **Backend health check:** http://localhost:8000/health
   - Should show: `{"status":"ok","environment":"development"}`

2. **API docs:** http://localhost:8000/docs
   - Interactive API documentation

3. **Frontend:** http://localhost:3000
   - Should show the SleepAssured app

---

## 📝 What You'll See

- **Sleep Plan Display** - Shows bedtime and wake time (once you have sleep data)
- **WHOOP Connection** - Button to connect WHOOP account
- **Weekly Adjustments** - Button appears after 7 days of data

---

## 🧪 Testing Without WHOOP

The app will work without WHOOP for testing:

1. The UI will load and show the connection prompt
2. You can test the backend API directly at http://localhost:8000/docs
3. Create a user and add test data via the API

---

## 🐛 Troubleshooting

**Backend won't start:**
- Check Python virtual environment is activated
- Verify all dependencies installed: `pip install -r requirements.txt`

**Frontend won't start:**
- Check Node.js is installed: `node --version`
- Reinstall dependencies: `npm install`

**Database errors:**
- Use SQLite option above, or
- Install PostgreSQL/Docker (see SETUP.md for details)

**Port already in use:**
- Backend: Change port in `start-backend.sh` or use `--port 8001`
- Frontend: Next.js will automatically use next available port

---

## 📚 Next Steps

1. **View the app** at http://localhost:3000
2. **Explore API docs** at http://localhost:8000/docs
3. **Set up WHOOP** (optional) - see SETUP.md for OAuth setup
4. **Add test data** via API to see the sleep plan in action

Enjoy! 🎉

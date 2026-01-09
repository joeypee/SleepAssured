# Local Development Setup Guide

## Quick Start

### Option 1: Using Docker (Recommended)

If you have Docker installed:

```bash
# Start PostgreSQL
docker-compose up -d postgres

# Wait a few seconds for database to initialize, then continue
```

### Option 2: Using Local PostgreSQL

If you have PostgreSQL installed locally, update the `DATABASE_URL` in `backend/.env`:

```bash
DATABASE_URL=postgresql://your_username:your_password@localhost:5432/sleepassured
```

Then create the database:

```bash
createdb sleepassured
```

### Option 3: Using SQLite (Quick Testing)

For quick testing without PostgreSQL, you can temporarily modify `backend/app/db/database.py`:

```python
# Change from:
engine = create_engine(settings.database_url, ...)

# To:
engine = create_engine("sqlite:///./sleepassured.db", ...)
```

And update `backend/.env`:
```
DATABASE_URL=sqlite:///./sleepassured.db
```

**Note:** SQLite is not recommended for production, but fine for local testing.

## Starting the Application

### 1. Start Backend (Terminal 1)

```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 2. Start Frontend (Terminal 2)

```bash
cd frontend
npm run dev
```

You should see:
```
- ready started server on 0.0.0.0:3000
```

### 3. Open in Browser

Navigate to: **http://localhost:3000**

## Verifying Setup

### Check Backend Health

Visit: http://localhost:8000/health

You should see:
```json
{"status":"ok","environment":"development"}
```

### Check API Docs

Visit: http://localhost:8000/docs

This shows the interactive API documentation.

## Troubleshooting

### Database Connection Error

If you see database connection errors:

1. **Check PostgreSQL is running:**
   ```bash
   # With Docker
   docker ps
   
   # Or check local PostgreSQL
   pg_isready
   ```

2. **Verify DATABASE_URL in backend/.env matches your setup**

3. **Check database exists:**
   ```bash
   psql -l | grep sleepassured
   ```

### Frontend Can't Connect to Backend

1. **Verify backend is running on port 8000:**
   ```bash
   curl http://localhost:8000/health
   ```

2. **Check NEXT_PUBLIC_API_URL in frontend/.env.local:**
   ```
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

3. **Restart frontend after changing .env.local**

### WHOOP OAuth Not Working

The WHOOP OAuth flow requires:
1. Register your app at https://developer.whoop.com
2. Get your Client ID and Client Secret
3. Update `backend/.env`:
   ```
   WHOOP_CLIENT_ID=your_actual_client_id
   WHOOP_CLIENT_SECRET=your_actual_client_secret
   ```
4. Set redirect URI in WHOOP dashboard: `http://localhost:3000/auth/callback`

**Note:** For local testing without WHOOP, you can still test the UI and backend logic. The WHOOP connection will just show an error when clicked.

## Testing Without WHOOP

You can test the app without WHOOP by:

1. **Creating a user manually via API:**
   ```bash
   curl -X POST http://localhost:8000/api/v1/users \
     -H "Content-Type: application/json" \
     -d '{"email":"test@example.com"}'
   ```

2. **Adding manual sleep records (if you add that endpoint later)**

3. **The sleep plan will initialize once you have sleep data**

## Next Steps

1. **Set up WHOOP credentials** (if you have a WHOOP account)
2. **Test the OAuth flow**
3. **Add some test sleep data** to see the CBT-I plan
4. **Test the weekly adjustment logic**

## Development Notes

- Backend auto-reloads on file changes (--reload flag)
- Frontend hot-reloads on file changes
- Database tables are auto-created on first run
- In production, use proper migrations (Alembic) instead

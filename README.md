# SleepAssured

A mobile-first CBT-I (Cognitive Behavioral Therapy for Insomnia) sleep app that uses WHOOP data as the primary source for sleep measurement. The app helps users overcome insomnia through evidence-based CBT-I rules.

## Architecture

- **Frontend**: Next.js PWA (installable web app)
- **Backend**: Python + FastAPI
- **Database**: PostgreSQL
- **Integration**: WHOOP API (OAuth 2.0 + Webhooks)

## Key Principles

- WHOOP sleep data is ingested automatically via OAuth 2.0 and webhooks
- WHOOP is the default source for sleep duration, awakenings, and efficiency
- Manual diary UI exists only to confirm or supplement WHOOP data
- All clinical decisions (sleep window, weekly adjustments) are made by deterministic CBT-I logic
- The app measures (via WHOOP), decides (via rules), and tells users exactly what to do (bedtime/wake time)

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ (or use Docker Compose)
- WHOOP Developer Account

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Copy environment file and configure:
```bash
cp .env.example .env
# Edit .env with your WHOOP credentials and database URL
```

5. Start PostgreSQL (if using Docker):
```bash
docker-compose up -d postgres
```

6. Run the backend:
```bash
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Copy environment file:
```bash
cp .env.example .env.local
# Edit .env.local with your API URL
```

4. Run the frontend:
```bash
npm run dev
```

## WHOOP Integration

1. Register your app in the [WHOOP Developer Dashboard](https://developer.whoop.com)
2. Obtain your `Client ID` and `Client Secret`
3. Configure redirect URI: `http://localhost:3000/auth/callback` (development)
4. Set up webhooks in the WHOOP dashboard pointing to your backend

## Development

The app follows a strict daily loop:
1. **Automatic sleep data** → WHOOP webhooks ingest sleep data
2. **Clear nightly plan** → CBT-I engine calculates bedtime/wake time
3. **Weekly adjustment** → After 7 days, sleep window is adjusted based on efficiency

## Project Structure

```
SleepAssured/
├── backend/
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── models/       # Database models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # Business logic (WHOOP, CBT-I)
│   │   ├── db/           # Database setup
│   │   ├── config.py     # Configuration
│   │   └── main.py       # FastAPI app
│   └── requirements.txt
├── frontend/
│   ├── app/              # Next.js app directory
│   ├── components/       # React components
│   └── lib/              # Utilities
└── docker-compose.yml    # PostgreSQL setup
```

## License

MIT

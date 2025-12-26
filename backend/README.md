# TypeFlow - Backend

## Setup

### Create Virtual Environment
```bash
python -m venv venv
```

### Activate Virtual Environment
Windows:
```bash
venv\Scripts\activate
```

Linux/Mac:
```bash
source venv/bin/activate
```

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Configure Environment
Copy `.env.example` to `.env` and update with your database credentials.

### Run Server
```bash
uvicorn app.main:app --reload
```

Server will start at: `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

## Database Setup

Make sure PostgreSQL is running, then the tables will be auto-created on first run.

## Testing
```bash
curl http://localhost:8000/health
```

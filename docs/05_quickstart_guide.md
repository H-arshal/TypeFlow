# Quick Start Guide - Adaptive Typing Platform

## 🎯 5-Minute Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- PostgreSQL (or use Docker)

---

## 📦 Option 1: Docker (Recommended for Quick Start)

### One-Command Setup

```bash
# Clone repo
git clone <your-repo-url>
cd adaptive-typing-platform

# Start everything with Docker
docker-compose up -d

# Initialize database
docker-compose exec backend python -c "from app.models.database import init_db; init_db()"

# Check services
curl http://localhost:8000/health        # Backend
open http://localhost:3000               # Frontend
```

### docker-compose.yml

```yaml
version: '3.8'

services:
  # PostgreSQL Database
  postgres:
    image: postgres:15-alpine
    container_name: typing-postgres
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: typing_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  # FastAPI Backend
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: typing-backend
    environment:
      DATABASE_URL: postgresql://postgres:postgres@postgres:5432/typing_db
      INFLUXDB_URL: http://influxdb:8086
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
    volumes:
      - ./backend:/app
    command: uvicorn app.main:app --host 0.0.0.0 --reload

  # React Frontend
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: typing-frontend
    ports:
      - "3000:3000"
    environment:
      REACT_APP_API_URL: http://localhost:8000
    depends_on:
      - backend
    volumes:
      - ./frontend/src:/app/src

  # InfluxDB (optional, for time-series metrics)
  influxdb:
    image: influxdb:2-alpine
    container_name: typing-influxdb
    environment:
      INFLUXDB_DB: typing
      INFLUXDB_ADMIN_USER: admin
      INFLUXDB_ADMIN_PASSWORD: admin123
    ports:
      - "8086:8086"
    volumes:
      - influxdb_data:/var/lib/influxdb2

volumes:
  postgres_data:
  influxdb_data:
```

---

## 🚀 Option 2: Manual Setup (For Development)

### Step 1: Backend Setup

```bash
# Create backend directory
mkdir -p adaptive-typing-platform/backend
cd adaptive-typing-platform/backend

# Create virtual environment
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate
# Activate (Windows)
# venv\Scripts\activate

# Create requirements.txt
cat > requirements.txt << 'EOF'
fastapi==0.104.1
uvicorn==0.24.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
numpy==1.24.3
pandas==2.0.3
pydantic==2.5.0
pydantic-settings==2.1.0
python-dotenv==1.0.0
pytest==7.4.3
EOF

# Install dependencies
pip install -r requirements.txt

# Create directory structure
mkdir -p app/{api,models,ml,core,schemas}
touch app/__init__.py app/main.py app/core/__init__.py app/api/__init__.py

# Create .env
cat > .env << 'EOF'
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/typing_db
EOF
```

### Step 2: Create Minimal Backend

**app/main.py**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Adaptive Typing Platform",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Typing Platform API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

# Placeholder endpoints for Phase 1
@app.post("/api/keystrokes/batch")
async def ingest_keystrokes(data: dict):
    return {"status": "success", "count": len(data.get("keystrokes", []))}

@app.get("/api/exercises/random")
async def get_random_exercise():
    return {
        "id": "exc-1",
        "text": "The quick brown fox jumps over the lazy dog",
        "difficulty": "easy"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
```

**Run backend**:
```bash
python -m uvicorn app.main:app --reload
```

Backend running at: `http://localhost:8000`

### Step 3: Frontend Setup

```bash
# In another terminal
cd ../frontend

# Initialize with Vite
npm create vite@latest . -- --template react-ts

# Install dependencies
npm install axios zustand

# Create .env
echo "VITE_API_URL=http://localhost:8000" > .env
```

### Step 4: Create Minimal Frontend Component

**src/App.tsx**

```typescript
import { useState, useRef } from 'react';
import axios from 'axios';
import './App.css';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

function App() {
  const [exerciseText, setExerciseText] = useState('');
  const [typedText, setTypedText] = useState('');
  const [isActive, setIsActive] = useState(false);
  const [stats, setStats] = useState({
    accuracy: 0,
    wpm: 0,
    keystrokes: 0
  });

  const fetchExercise = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/exercises/random`);
      setExerciseText(response.data.text);
      setTypedText('');
      setStats({ accuracy: 0, wpm: 0, keystrokes: 0 });
    } catch (error) {
      console.error('Failed to fetch exercise:', error);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (!isActive) return;

    const newTypedText = e.currentTarget.value;
    setTypedText(newTypedText);

    // Calculate stats
    const correct = [...newTypedText].filter(
      (char, idx) => char === exerciseText[idx]
    ).length;
    const accuracy = newTypedText.length > 0
      ? Math.round((correct / newTypedText.length) * 100)
      : 0;

    setStats({
      accuracy,
      wpm: Math.round((newTypedText.length / 5) / 0.5), // Rough estimate
      keystrokes: newTypedText.length
    });
  };

  const renderExercise = () => {
    return exerciseText.split('').map((char, idx) => {
      let color = 'text-gray-400';

      if (idx < typedText.length) {
        color = typedText[idx] === char ? 'text-green-600' : 'text-red-600';
      } else if (idx === typedText.length) {
        color = 'bg-blue-200';
      }

      return (
        <span key={idx} className={color}>
          {char}
        </span>
      );
    });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-8">
      <div className="max-w-3xl mx-auto">
        <h1 className="text-4xl font-bold text-center mb-2 text-gray-800">
          Adaptive Typing Trainer
        </h1>
        <p className="text-center text-gray-600 mb-8">
          Learn to type faster with AI-powered adaptive exercises
        </p>

        {/* Stats */}
        <div className="grid grid-cols-3 gap-4 mb-8">
          <div className="bg-white p-4 rounded-lg shadow">
            <p className="text-sm text-gray-600">Accuracy</p>
            <p className="text-3xl font-bold text-green-600">{stats.accuracy}%</p>
          </div>
          <div className="bg-white p-4 rounded-lg shadow">
            <p className="text-sm text-gray-600">WPM</p>
            <p className="text-3xl font-bold text-blue-600">{stats.wpm}</p>
          </div>
          <div className="bg-white p-4 rounded-lg shadow">
            <p className="text-sm text-gray-600">Keys</p>
            <p className="text-3xl font-bold text-purple-600">{stats.keystrokes}</p>
          </div>
        </div>

        {/* Exercise Display */}
        <div className="bg-white rounded-lg shadow-lg p-8 mb-6">
          <div className="text-xl font-mono leading-relaxed text-gray-800 min-h-24">
            {exerciseText ? renderExercise() : 'Click "Start Exercise" to begin'}
          </div>
        </div>

        {/* Input */}
        {isActive && (
          <input
            type="text"
            value={typedText}
            onChange={(e) => setTypedText(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Start typing..."
            autoFocus
            className="w-full px-4 py-3 border-2 border-blue-500 rounded-lg focus:outline-none focus:border-blue-700 mb-6"
          />
        )}

        {/* Buttons */}
        <div className="flex gap-4 justify-center">
          <button
            onClick={() => {
              fetchExercise();
              setIsActive(true);
            }}
            className="px-8 py-3 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 transition"
          >
            Start Exercise
          </button>
          {isActive && (
            <button
              onClick={() => setIsActive(false)}
              className="px-8 py-3 bg-red-600 text-white rounded-lg font-semibold hover:bg-red-700 transition"
            >
              End Exercise
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
```

**src/App.css**

```css
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
}
```

**Run frontend**:
```bash
npm run dev
```

Frontend running at: `http://localhost:5173`

---

## 🧪 Testing the Setup

### Test Backend API

```bash
# Health check
curl http://localhost:8000/health

# Get random exercise
curl http://localhost:8000/api/exercises/random

# Submit keystrokes
curl -X POST http://localhost:8000/api/keystrokes/batch \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "sess-123",
    "user_id": "user-123",
    "keystrokes": [
      {
        "timestamp": 1702637000000,
        "expected_char": "a",
        "typed_char": "a",
        "inter_key_latency": 45,
        "position_in_word": 0,
        "word_length": 5,
        "correct": true
      }
    ]
  }'
```

### Test Frontend

1. Open `http://localhost:5173` in browser
2. Click "Start Exercise"
3. Type the displayed text
4. Watch real-time stats update
5. Click "End Exercise"

---

## 📊 Database Setup (PostgreSQL)

### Using Docker

```bash
docker run -d \
  --name typing-postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=typing_db \
  -p 5432:5432 \
  postgres:15-alpine
```

### Connect with psql

```bash
psql -h localhost -U postgres -d typing_db

# Inside psql
\dt                    # List tables
SELECT * FROM users;   # Check users table
```

---

## 🔗 Full System Architecture

```
┌─────────────────────────────────────────────────────────┐
│              FRONTEND (React + TypeScript)               │
│  - TypingInterface Component                            │
│  - Real-time stats (WPM, Accuracy, Keystrokes)         │
│  - Exercise display with character coloring            │
│  - Keystroke capture & batching                        │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP/REST API
                       ↓
┌─────────────────────────────────────────────────────────┐
│         BACKEND (FastAPI + Python)                      │
│  - /api/keystrokes/batch        (POST)                 │
│  - /api/exercises/random         (GET)                  │
│  - /api/users/create            (POST)                  │
│  - /health                       (GET)                  │
└──────────────────────┬──────────────────────────────────┘
                       │ SQLAlchemy ORM
                       ↓
┌─────────────────────────────────────────────────────────┐
│            DATABASE (PostgreSQL)                        │
│  - users        (id, email, username, stats)          │
│  - sessions     (id, user_id, accuracy, wpm)          │
│  - keystrokes   (id, session_id, char, correct)       │
│  - exercises    (id, text, difficulty, target_keys)   │
└─────────────────────────────────────────────────────────┘
```

---

## ✅ Verification Checklist

- [ ] Backend running at `http://localhost:8000`
- [ ] Frontend running at `http://localhost:5173` or `http://localhost:3000`
- [ ] PostgreSQL database accessible
- [ ] API health check returns `{"status": "healthy"}`
- [ ] Can fetch random exercise via API
- [ ] Can type in frontend and see real-time stats
- [ ] Stats update correctly (accuracy, WPM)

---

## 🚀 Next Steps (Week 2)

1. **Database Models**: Implement SQLAlchemy models (from backend_guide.md)
2. **Keystroke Storage**: Persist keystrokes to PostgreSQL
3. **Skill Model**: Implement Bayesian per-key skill estimation
4. **Exercise Generator**: Create exercises targeting weak keys
5. **User Dashboard**: Show improvement trends
6. **A/B Testing**: Set up experiment tracking

---

## 📚 Documentation Files

- `implementation_guide.md` - High-level roadmap
- `backend_guide.md` - Detailed backend implementation
- `frontend_guide.md` - React component details (coming next)
- `ml_models_guide.md` - ML pipeline & training (coming next)

---

## 🆘 Troubleshooting

### Backend won't start
```bash
# Check if port 8000 is in use
lsof -i :8000

# Check Python version (need 3.9+)
python --version

# Check dependencies installed
pip list | grep fastapi
```

### Frontend connection error
```bash
# Check backend is running
curl http://localhost:8000/health

# Check VITE_API_URL in .env
cat .env

# Check browser console for CORS errors
# (Backend CORS should allow http://localhost:5173)
```

### Database connection error
```bash
# Check PostgreSQL is running
psql -h localhost -U postgres -d postgres -c "SELECT 1"

# Verify connection string in .env
cat .env | grep DATABASE_URL

# Check credentials match
# Default: postgres:postgres@localhost:5432/typing_db
```

---

## 📞 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review terminal error messages
3. Check documentation in `/docs` folder
4. Open an issue on GitHub


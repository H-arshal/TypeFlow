# Phase 1 Implementation Checklist

## ✅ Before You Start

- [ ] **Environment Setup**
  - [ ] Python 3.9+ installed: `python --version`
  - [ ] Node.js 18+ installed: `node --version`
  - [ ] Git installed and configured
  - [ ] PostgreSQL installed or Docker ready
  - [ ] All documentation files downloaded

- [ ] **Project Setup**
  - [ ] Create project directory: `mkdir adaptive-typing-platform`
  - [ ] Initialize git repo: `git init`
  - [ ] Create README.md
  - [ ] Create .gitignore for Python & Node

---

## 📋 Week 1 Tasks

### Day 1-2: Backend Foundation

- [ ] Create backend project structure
  ```
  backend/
  ├── app/
  │   ├── __init__.py
  │   ├── main.py
  │   ├── core/
  │   │   ├── __init__.py
  │   │   └── config.py
  │   ├── models/
  │   │   ├── __init__.py
  │   │   ├── database.py
  │   │   └── user.py
  │   ├── api/
  │   │   ├── __init__.py
  │   │   └── keystrokes.py
  │   ├── schemas/
  │   │   ├── __init__.py
  │   │   └── keystroke.py
  │   └── ml/
  │       ├── __init__.py
  │       └── skill_model.py
  ├── venv/
  ├── requirements.txt
  ├── .env
  └── .env.example
  ```

- [ ] Create `requirements.txt` with dependencies
- [ ] Create virtual environment: `python -m venv venv`
- [ ] Activate venv: `source venv/bin/activate`
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Create `.env.example` and `.env` files
- [ ] Implement `app/core/config.py`
- [ ] Implement `app/models/database.py`
- [ ] Test database connection

### Day 3-4: Database Schema

- [ ] Implement `User` model in `app/models/user.py`
- [ ] Implement `Session` model
- [ ] Implement `Keystroke` model
- [ ] Implement `Exercise` model
- [ ] Create initial database tables
  ```bash
  python -c "from app.models.database import init_db; init_db()"
  ```
- [ ] Verify tables in PostgreSQL
  ```sql
  \dt  -- List all tables
  ```
- [ ] Create database migrations (optional but recommended)

### Day 5-7: API Endpoints

- [ ] Implement `app/main.py` with FastAPI setup
  - [ ] Health check endpoint: `GET /health`
  - [ ] Root endpoint: `GET /`
- [ ] Implement `app/api/keystrokes.py`
  - [ ] `POST /api/keystrokes/batch` - Ingest keystrokes
  - [ ] `GET /api/keystrokes/session/{session_id}/stats` - Session stats
  - [ ] `GET /api/keystrokes/user/{user_id}/weakest-keys` - Weakest keys
  - [ ] `POST /api/keystrokes/session/{session_id}/end` - End session
- [ ] Implement `app/schemas/keystroke.py` with Pydantic models
- [ ] Test all endpoints with curl or Postman
- [ ] Verify Swagger docs at `http://localhost:8000/docs`

### Running Backend Tests

```bash
# Start server
uvicorn app.main:app --reload

# In another terminal, test endpoints
curl http://localhost:8000/health
curl http://localhost:8000/docs  # Swagger UI
```

---

## 🎨 Week 1-2: Frontend Foundation

### Day 3-4: Project Setup

- [ ] Create frontend project structure
  ```
  frontend/
  ├── src/
  │   ├── App.tsx
  │   ├── App.css
  │   ├── main.tsx
  │   ├── components/
  │   │   ├── TypingInterface.tsx
  │   │   └── StatDisplay.tsx
  │   ├── hooks/
  │   │   └── useKeystrokeCapture.ts
  │   ├── services/
  │   │   └── apiClient.ts
  │   └── styles/
  │       └── globals.css
  ├── public/
  ├── package.json
  ├── tsconfig.json
  ├── vite.config.ts
  └── index.html
  ```

- [ ] Initialize with Vite: `npm create vite@latest . -- --template react-ts`
- [ ] Install dependencies
  ```bash
  npm install axios zustand tailwindcss
  npm install -D typescript @types/react @types/react-dom
  ```
- [ ] Configure Vite for development
- [ ] Create `.env` with API endpoint

### Day 5-7: Core Components

- [ ] Implement `useKeystrokeCapture.ts` hook
  - [ ] Keystroke event listeners
  - [ ] Inter-key latency calculation
  - [ ] Batch creation
  - [ ] Statistics computation

- [ ] Implement `TypingInterface.tsx` component
  - [ ] Exercise text display
  - [ ] Character coloring (correct/incorrect)
  - [ ] Input field
  - [ ] Start/Stop buttons

- [ ] Implement `apiClient.ts`
  - [ ] API base URL setup
  - [ ] Keystroke batch submission
  - [ ] Exercise fetching
  - [ ] Error handling

- [ ] Implement basic `App.tsx`
  - [ ] Import TypingInterface
  - [ ] Pass props (exercise_text, user_id)
  - [ ] Basic styling

### Running Frontend Tests

```bash
npm run dev
# Open http://localhost:5173 in browser
```

---

## 🧠 Week 2: Skill Model Implementation

- [ ] Implement `PerKeySkillModel` class in `app/ml/skill_model.py`
  - [ ] Beta-Binomial conjugate prior
  - [ ] `update_key()` method
  - [ ] `predict_error_probability()` method
  - [ ] `get_weakest_keys()` method
  - [ ] `to_dict()` and `from_dict()` serialization

- [ ] Implement `BigramDifficultyModel` class
  - [ ] Bigram tracking
  - [ ] Error probability calculation
  - [ ] Difficult bigrams extraction

- [ ] Integrate skill model with keystroke API
  - [ ] Load user's skill model on keystroke batch
  - [ ] Update with new keystrokes
  - [ ] Save to database

- [ ] Test skill model
  ```python
  from app.ml.skill_model import PerKeySkillModel
  
  model = PerKeySkillModel("user-123")
  model.update_key('a', True)
  model.update_key('a', True)
  model.update_key('a', False)
  
  error_prob = model.predict_error_probability('a')
  weakest = model.get_weakest_keys(5)
  ```

---

## 🔗 Integration Testing (Week 2)

### Full End-to-End Flow

1. **User Creation**
   ```bash
   curl -X POST "http://localhost:8000/api/users/create?email=test@example.com&username=testuser"
   ```

2. **Start Typing**
   - Open frontend at `http://localhost:5173`
   - Click "Start Exercise"
   - Type characters

3. **Verify Keystroke Ingestion**
   ```bash
   curl "http://localhost:8000/api/keystrokes/session/{session_id}/stats"
   ```

4. **Check Skill Estimation**
   ```bash
   curl "http://localhost:8000/api/keystrokes/user/{user_id}/weakest-keys"
   ```

5. **Verify Database**
   ```bash
   psql -h localhost -U postgres -d typing_db
   SELECT COUNT(*) FROM keystrokes;
   SELECT * FROM sessions LIMIT 1;
   ```

---

## 🧪 Testing Checklist

### Unit Tests to Write

- [ ] Test `PerKeySkillModel` class
  - [ ] Bayesian update logic
  - [ ] Probability calculations
  - [ ] Serialization

- [ ] Test API endpoints
  - [ ] Keystroke batch ingestion
  - [ ] Stats calculation
  - [ ] Error handling

- [ ] Test React components
  - [ ] Keystroke capture hook
  - [ ] Character rendering
  - [ ] Stats display

### Integration Tests

- [ ] End-to-end keystroke flow
- [ ] Database persistence
- [ ] API response formats
- [ ] Frontend-backend communication

### Manual Testing

- [ ] Type normally in interface
- [ ] Type with deliberate errors
- [ ] Check stats accuracy
- [ ] Verify no data loss
- [ ] Test with different keyboard layouts (if implementing)

---

## 📊 Success Criteria (Phase 1 Complete)

### Functionality
- [ ] User can type in interface without lag
- [ ] Keystrokes captured with >99% accuracy
- [ ] Data stored in PostgreSQL
- [ ] Session statistics computed correctly
- [ ] Skill model produces reasonable estimates
- [ ] API documentation complete (Swagger)

### Performance
- [ ] Keystroke API responds in <100ms
- [ ] Frontend renders smoothly (60 FPS)
- [ ] No memory leaks
- [ ] Database queries optimized

### Code Quality
- [ ] All functions have docstrings
- [ ] Type hints throughout
- [ ] Error handling in place
- [ ] Logging implemented
- [ ] Code is DRY (Don't Repeat Yourself)

### Documentation
- [ ] README with setup instructions
- [ ] API endpoints documented
- [ ] Database schema documented
- [ ] Skill model explained
- [ ] Deployment steps clear

---

## 🐛 Debugging Guide

### Common Issues & Solutions

**Backend Won't Start**
```
Error: ModuleNotFoundError: No module named 'fastapi'
Fix: pip install -r requirements.txt
```

**Database Connection Failed**
```
Error: could not connect to database
Fix: Ensure PostgreSQL is running, check .env DATABASE_URL
```

**Frontend Can't Reach Backend**
```
Error: CORS error in browser console
Fix: Check VITE_API_URL in .env, verify backend CORS setup
```

**Port Already in Use**
```
Error: Address already in use
Fix: 
  Backend: lsof -i :8000 | grep LISTEN | awk '{print $2}' | xargs kill -9
  Frontend: lsof -i :5173 | grep LISTEN | awk '{print $2}' | xargs kill -9
```

**Keystrokes Not Saving**
```
Debug:
  1. Check browser network tab for API calls
  2. Check backend logs for errors
  3. Verify PostgreSQL has data: SELECT COUNT(*) FROM keystrokes;
  4. Check API response status codes
```

---

## 📚 Reference Files Created

For detailed implementation, refer to:
- `typing_platform_analysis.md` - Architecture & design
- `implementation_guide.md` - Code templates
- `backend_guide.md` - Backend details
- `quickstart_guide.md` - Setup guide
- `complete_roadmap.md` - Full timeline

---

## 🎯 Daily Standup Template

Keep track of progress with daily notes:

```
## Day X Progress

### Completed
- [ ] Item 1
- [ ] Item 2

### In Progress
- [ ] Item 3

### Blockers
- Issue A
- Issue B

### Tomorrow's Plan
- Task 1
- Task 2

### Time Spent
8 hours
```

---

## 📈 Progress Tracking

Use this to track completion:

```
Week 1:
├─ Day 1-2: Backend setup           ▓▓▓▓░░░░░░ (40%)
├─ Day 3-4: Database schema          ░░░░░░░░░░ (0%)
└─ Day 5-7: API endpoints            ░░░░░░░░░░ (0%)

Week 2:
├─ Day 1-3: Frontend setup           ░░░░░░░░░░ (0%)
├─ Day 4-5: React components         ░░░░░░░░░░ (0%)
├─ Day 6-7: Integration testing      ░░░░░░░░░░ (0%)
└─ Final: Polish & docs               ░░░░░░░░░░ (0%)
```

---

## 🚀 Ready to Launch Phase 2

After completing Phase 1, you'll be ready for:
- LSTM/Transformer models
- Exercise generation
- Adaptive selection
- Performance optimization

---

## 💾 Backup & Version Control

- [ ] Initialize git: `git init`
- [ ] Create `.gitignore`
- [ ] Make daily commits
- [ ] Push to GitHub/GitLab
- [ ] Tag releases (Phase 1 complete, etc.)

---

**Last Updated**: December 2025  
**Phase 1 Estimated Duration**: 80-100 hours (2-3 weeks at 30-40 hours/week)  
**Status**: Ready to Start

Good luck! 🚀

<div align="center">

# ⌨️ TypeFlow

### AI-Powered Typing Tutor with Machine Learning

**Master your typing skills with intelligent practice and real-time ML-driven feedback**

[![FastAPI](https://img.shields.io/badge/FastAPI-0.124-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.9-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org/)

[Features](#-features) • [Quick Start](#-quick-start) • [Tech Stack](#️-tech-stack) • [API](#-api-endpoints) • [Contributing](#-contributing)

</div>

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🧠 **Bayesian Skill Tracking** | Per-key proficiency modeling using Beta-Bernoulli conjugate priors |
| 📊 **Real-time Analytics** | Live WPM, accuracy, and progress visualization as you type |
| 🎨 **Interactive Heatmap** | Visual keyboard showing your strengths and weaknesses |
| 🔄 **Adaptive Exercises** | ML-generated practice paragraphs focused on your weak keys |
| 🔐 **Secure Authentication** | JWT-based accounts with bcrypt password hashing |
| 📈 **Progress Dashboard** | Comprehensive skill profiles and improvement tracking |

---

## 🚀 Quick Start

### Prerequisites

| Requirement | Version |
|-------------|---------|
| Python | 3.9+ |
| Node.js | 18+ |
| PostgreSQL | 16+ (locally installed) |

### 1️⃣ Clone & Setup Database

```bash
# Clone the repository
git clone https://github.com/H-arshal/TypeFlow.git
cd TypeFlow
```

**Database Setup (PostgreSQL):**
```sql
-- Connect to PostgreSQL and create the database
CREATE DATABASE typing_db;
```

### 2️⃣ Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate      # Windows
source venv/bin/activate     # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your database credentials

# Initialize database tables
python scripts/init_db.py

# Start the backend server
uvicorn app.main:app --reload
```

> 🌐 **Backend:** http://localhost:8000  
> 📚 **API Docs:** http://localhost:8000/docs

### 3️⃣ Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

> 🌐 **Frontend:** http://localhost:5173

### 4️⃣ Start Practicing!

1. Navigate to `http://localhost:5173/register`
2. Create an account with email and password
3. Start typing and watch your skills improve! 🎉

---

## 🛠️ Tech Stack

<table>
<tr>
<td valign="top" width="33%">

### Backend
- **FastAPI** - Modern Python API
- **PostgreSQL** - Database
- **SQLAlchemy** - ORM
- **JWT** - Authentication
- **Bcrypt** - Password hashing
- **NumPy/SciPy** - ML computations

</td>
<td valign="top" width="33%">

### Frontend
- **React 19** - UI Library
- **TypeScript** - Type Safety
- **Vite** - Build Tool
- **TailwindCSS** - Styling
- **Axios** - HTTP Client
- **Lucide** - Icons

</td>
<td valign="top" width="34%">

### Machine Learning
- **Bayesian Model** - Per-key skill estimation
- **Bigram Analysis** - Transition difficulty
- **Adaptive Selection** - Personalized exercises

</td>
</tr>
</table>

---

## 📁 Project Structure

```
typeflow/
├── backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── api/            # REST API endpoints
│   │   ├── core/           # Configuration & JWT
│   │   ├── ml/             # Machine Learning models
│   │   ├── models/         # SQLAlchemy models
│   │   └── schemas/        # Pydantic schemas
│   ├── scripts/            # Utility scripts
│   ├── tests/              # Unit tests
│   └── requirements.txt
│
├── frontend/               # React + TypeScript
│   ├── src/
│   │   ├── components/     # UI Components
│   │   ├── pages/          # Page Components
│   │   ├── context/        # React Context
│   │   └── services/       # API Client
│   └── package.json
│
├── docs/                   # Documentation
└── docker-compose.yml      # PostgreSQL setup
```

---

## 📊 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/auth/register` | Create new account |
| `POST` | `/api/auth/login` | Login with credentials |
| `GET` | `/api/auth/me` | Get current user info |

### Keystrokes & Skills
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/keystrokes/batch` | Submit typing data |
| `GET` | `/api/keystrokes/session/{id}/stats` | Session statistics |
| `GET` | `/api/keystrokes/user/{id}/skill-profile` | Full skill profile |
| `GET` | `/api/keystrokes/user/{id}/weakest-keys` | Identify weak keys |

### Exercises
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/exercises/random` | Get random exercise |
| `GET` | `/api/exercises/adaptive` | Get personalized exercise |
| `GET` | `/api/exercises/list` | List all exercises |

> 📖 **Full API documentation:** http://localhost:8000/docs

---

## ⚙️ Configuration

Create `backend/.env` from the example:

```bash
cp backend/.env.example backend/.env
```

Required environment variables:

```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/typing_db
JWT_SECRET_KEY=your-super-secret-key-change-in-production
API_HOST=0.0.0.0
API_PORT=8000
ENVIRONMENT=development
```

---

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest tests/

# Utility scripts
python scripts/verify_db.py      # Test database connection
python scripts/test_bcrypt.py    # Test password hashing
python scripts/test_jwt.py       # Test JWT tokens
```

---

## 🗺️ Roadmap

- [x] Backend API with FastAPI
- [x] PostgreSQL database with SQLAlchemy
- [x] JWT authentication system
- [x] Bayesian ML skill models
- [x] React frontend with TypeScript
- [x] Real-time typing interface
- [x] Skill dashboard with heatmap
- [x] Adaptive exercise selection
- [ ] Historical progress charts
- [ ] Competitive leaderboards
- [ ] Docker deployment
- [ ] Email verification
- [ ] Password reset flow

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 🙏 Acknowledgments

- **Exercise Dataset:** 30,121 typing paragraphs for practice
- **ML Models:** Bayesian Beta-Bernoulli conjugate priors
- **UI Design:** Modern light theme with professional aesthetics

---

<div align="center">

**[⬆ Back to Top](#️-typeflow)**

Made with ❤️ for improving typing skills through intelligent practice

</div>

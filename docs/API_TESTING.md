# API Endpoints Testing Guide

## All Available Endpoints

### Health & Info
- `GET /` - API information
- `GET /health` - Health check
- `GET /docs` - Interactive API documentation (Swagger)

### Users API (`/api/users`)
1. **POST /api/users/create** - Create new user
2. **GET /api/users/{user_id}** - Get user profile
3. **GET /api/users/{user_id}/stats** - Get detailed stats

### Keystrokes API (`/api/keystrokes`)
1. **POST /api/keystrokes/batch** - Ingest keystroke batch
2. **GET /api/keystrokes/session/{session_id}/stats** - Get session stats
3. **POST /api/keystrokes/session/{session_id}/end** - End session
4. **GET /api/keystrokes/user/{user_id}/weakest-keys** - Get problem keys

### Exercises API (`/api/exercises`)
1. **GET /api/exercises/random** -Get random exercise
2. **POST /api/exercises/seed** - Seed sample exercises
3. **GET /api/exercises/list** - List all exercises

---

## Testing Examples

### 1. Create a User
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/api/users/create" `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"email":"test@example.com","username":"testuser"}' `
  -UseBasicParsing
```

### 2. Seed Exercises
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/api/exercises/seed" `
  -Method POST `
  -UseBasicParsing
```

### 3. Get Random Exercise
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/api/exercises/random" `
  -UseBasicParsing
```

### 4. Submit Keystrokes (save as test-keystrokes.json first)
```json
{
  "session_id": "test-session-1",
  "user_id": "user-id-here",
  "keystrokes": [
    {
      "timestamp": 1702637000000,
      "expected_char": "T",
      "typed_char": "T",
      "inter_key_latency": 0,
      "position_in_word": 0,
      "word_length": 3,
      "correct": true
    },
    {
      "timestamp": 1702637100,
      "expected_char": "h",
      "typed_char": "h",
      "inter_key_latency": 100,
      "position_in_word": 1,
      "word_length": 3,
      "correct": true
    }
  ]
}
```

Then:
```powershell
$Body = Get-Content test-keystrokes.json -Raw
Invoke-WebRequest -Uri "http://localhost:8000/api/keystrokes/batch" `
  -Method POST `
  -ContentType "application/json" `
  -Body $Body `
  -UseBasicParsing
```

### 5. Get Session Stats
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/api/keystrokes/session/test-session-1/stats" `
  -UseBasicParsing
```

---

## Interactive Testing (Recommended!)

**Open in browser:** http://localhost:8000/docs

This provides a beautiful Swagger UI where you can:
- See all endpoints
- Test them directly
- View request/response schemas
- See example data

---

## Quick Test Script

Save as `test-api.ps1`:

```powershell
# Test all endpoints
Write-Host "Testing API Endpoints..." -ForegroundColor Green

# 1. Health check
Write-Host "`n1. Health Check" -ForegroundColor Yellow
Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing

# 2. Seed exercises
Write-Host "`n2. Seeding Exercises" -ForegroundColor Yellow
Invoke-WebRequest -Uri "http://localhost:8000/api/exercises/seed" -Method POST -UseBasicParsing

# 3. Get random exercise
Write-Host "`n3. Getting Random Exercise" -ForegroundColor Yellow
Invoke-WebRequest -Uri "http://localhost:8000/api/exercises/random" -UseBasicParsing

# 4. Create user
Write-Host "`n4. Creating User" -ForegroundColor Yellow
$userBody = '{"email":"demo@example.com","username":"demouser"}'
Invoke-WebRequest -Uri "http://localhost:8000/api/users/create" `
  -Method POST -ContentType "application/json" `
  -Body $userBody -UseBasicParsing

Write-Host "`n✅ All tests complete!" -ForegroundColor Green
```

Run with: `.\test-api.ps1`

# Backend Scripts

This folder contains utility and maintenance scripts for the TypeFlow backend.

## Database Scripts

- **`init_db.py`** - Initialize database tables from SQLAlchemy models
- **`migrate_add_auth.py`** - Migration script to add authentication columns to users table
- **`check_columns.py`** - Verify database schema and column structure
- **`debug_users.py`** - Debug script to inspect user data and skill profiles
- **`verify_db.py`** - Verify database connectivity and basic operations

## Testing Scripts

- **`test_bcrypt.py`** - Test bcrypt password hashing compatibility
- **`test_jwt.py`** - Test JWT token generation and validation
- **`test_manual_reg.py`** - Manual registration flow testing (bypasses API)
- **`test_reg.py`** - Registration endpoint testing
- **`test_exercises.py`** - Exercise generation and retrieval testing
- **`test_paragraphs.py`** - Paragraph dataset loading verification

## Usage

All scripts should be run from the `backend/` directory with the virtual environment activated:

```bash
cd backend
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

python scripts/init_db.py
```

## Notes

- These scripts are for development and debugging only
- Do not run migration scripts in production without backing up data
- Test scripts may create temporary data in the database

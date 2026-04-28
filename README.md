# Smart Budget Tracker (Flask)

## Features
- Session-based authentication (Flask-Login)
- Expense CRUD (add, edit, delete, list)
- Monthly budget tracking
- Dashboard with month totals and remaining budget
- SQLAlchemy models, MySQL-ready (`mysql+pymysql://...`)

## Quick start (SQLite default)
1. Create venv and install deps:
   - `pip install -r requirements.txt`
2. Run:
   - `python run.py`
3. Open:
   - `http://127.0.0.1:5000`

## MySQL setup
Set `DATABASE_URL` in your environment (or copy `.env.example` to `.env` and fill it in):

`mysql+pymysql://user:password@localhost:3306/smart_budget?charset=utf8mb4`

## Notes
On first run the app will auto-create tables via `db.create_all()`.


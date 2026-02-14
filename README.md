# RedditNation

Reddit lead-scout: find ideal customers by monitoring subreddits. Users connect their Reddit account via OAuth, configure campaigns (product, keywords, subreddits), and get a dashboard of leads—with optional reply/DM outreach.

## Project structure

- **backend/** – FastAPI API, PostgreSQL, Celery worker, Reddit OAuth and monitor. See [backend/README.md](backend/README.md).

## Quick start

1. Clone the repo and go to the backend:
   ```bash
   git clone https://github.com/YOUR_USERNAME/RedditNation.git
   cd RedditNation/backend
   ```
2. Copy `backend/.env.example` to `backend/.env` and set your Reddit app credentials, database URL, and `SECRET_KEY`.
3. Run migrations: `alembic upgrade head`
4. Start the API: `uvicorn app.main:app --reload --port 8000`
5. (Optional) Start Celery worker and beat for 24/7 monitoring.

API docs: http://localhost:8000/docs

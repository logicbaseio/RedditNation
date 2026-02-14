# RedditNation Backend

Backend for the Reddit lead-scout: monitor subreddits, match keywords, store leads, optional outreach.

## Structure

```
backend/
├── app/
│   ├── main.py           # FastAPI app
│   ├── config.py         # Settings from env
│   ├── database.py       # SQLAlchemy engine, session, Base
│   ├── models/           # User, RedditAccount, Campaign, Lead, OutreachLog
│   ├── schemas/          # Pydantic request/response
│   ├── core/             # security (JWT), reddit_client (PRAW)
│   ├── services/         # matching_service, lead_service
│   ├── api/
│   │   ├── deps.py       # get_db, get_current_user
│   │   └── v1/           # auth, campaigns, leads
│   └── tasks/            # Celery app, monitor task (run_monitor_cycle)
├── alembic/              # Migrations
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

## Setup

1. Copy `.env.example` to `.env` and set `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `SECRET_KEY`, etc.
2. Create a Reddit app at https://www.reddit.com/prefs/apps:
   - Choose **"web app"**
   - Set **redirect uri** to your callback URL (e.g. `http://localhost:8000/api/v1/reddit/callback`)
   - Copy client ID (under the app name) and client secret
3. Install deps and run migrations:

   ```bash
   cd backend
   pip install -r requirements.txt
   alembic upgrade head
   ```

4. Run API: `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
5. Run Celery worker + beat (separate terminals or use Docker):

   ```bash
   celery -A app.tasks.celery_app worker --loglevel=info
   celery -A app.tasks.celery_app beat --loglevel=info
   ```

## Docker

From `backend/`:

```bash
docker compose up --build
```

Runs: API (8000), worker, beat, PostgreSQL, Redis. Run migrations once after first up:

```bash
docker compose run --rm api alembic upgrade head
```

## API

- **POST /api/v1/auth/register** – register (email, password)
- **POST /api/v1/auth/login** – returns JWT
- **GET /api/v1/auth/me** – current user (Bearer token)
- **GET/POST /api/v1/campaigns** – list, create campaigns
- **GET/PATCH/DELETE /api/v1/campaigns/{id}** – get, update, delete campaign
- **GET /api/v1/leads** – list leads (query: `campaign_id`, `status`, `limit`, `offset`)
- **GET/PATCH /api/v1/leads/{id}** – get, update lead (status, notes)
- **GET /api/v1/reddit/connect** – returns Reddit OAuth URL (user redirects there to connect account)
- **GET /api/v1/reddit/callback** – Reddit redirects here after auth; exchanges code and redirects to frontend
- **GET /api/v1/reddit/accounts** – list connected Reddit accounts
- **DELETE /api/v1/reddit/accounts/{id}** – disconnect a Reddit account

Docs: http://localhost:8000/docs

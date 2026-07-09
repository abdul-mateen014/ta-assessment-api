# ta-assessment-api

This is my backend submission for the TechAbout assessment.
I kept it small on purpose: one FastAPI app, PostgreSQL, Alembic migrations, seeded sample data, and tests that cover the main workflow.

## What it does

- A candidate can fetch the assessment brief using a private token.
- A candidate can submit a work link, file reference, time taken, notes, and challenges.
- An HR reviewer can list submissions and filter them by role, status, city, score range, and submitted date.
- An HR reviewer can add a score, decision, and private note.
- Every important action is recorded in the audit log.

## Tech stack

- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- Pytest

## Project structure

- `app/` - main application code
- `alembic/` - database migrations
- `seed.py` - sample data loader
- `tests/` - automated tests

## Setup

1. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

2. Create the PostgreSQL database and make sure your `.env` has the right connection string.

3. Run migrations:

   ```powershell
   alembic upgrade head
   ```

4. Load sample data:

   ```powershell
   python seed.py
   ```

5. Start the app:

   ```powershell
   python -m uvicorn app.main:app --port 8000
   ```

6. Open the API docs:

   - http://127.0.0.1:8000/docs
   - http://127.0.0.1:8000/redoc

## Environment variables

Example `.env` values:

```env
DATABASE_URL=postgresql+psycopg2://postgres:your_password@localhost:5432/ta_assessment
JWT_SECRET=some-long-random-secret
JWT_ALGORITHM=HS256
JWT_EXPIRES_MINUTES=120
RATE_LIMIT_PER_MINUTE=60
```

## Sample API flow

### 1) Reviewer login

```bash
curl -X POST http://127.0.0.1:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"hr@example.com\",\"password\":\"hrpass123\"}"
```

### 2) Candidate fetches brief

```bash
curl http://127.0.0.1:8000/api/brief \
  -H "Authorization: Bearer token_alice"
```

### 3) Candidate submits work

```bash
curl -X POST http://127.0.0.1:8000/api/submissions \
  -H "Authorization: Bearer token_alice" \
  -H "Content-Type: application/json" \
  -d "{\"work_link\":\"https://github.com/example/repo\",\"file_ref\":\"submission.zip\",\"time_taken\":120,\"notes\":\"My submission\",\"challenges\":\"Handled PostgreSQL setup\"}"
```

### 4) HR lists submissions

```bash
curl http://127.0.0.1:8000/api/submissions \
  -H "Authorization: Bearer <hr_jwt_token>"
```

### 5) HR adds a review

```bash
curl -X POST http://127.0.0.1:8000/api/submissions/1/reviews \
  -H "Authorization: Bearer <hr_jwt_token>" \
  -H "Content-Type: application/json" \
  -d "{\"score\":87,\"decision\":\"accept\",\"private_note\":\"Good work\"}"
```

## Design decisions and tradeoffs

- I used a clean REST API because the assessment asked for something easy to review and explain.
- I kept the business flow explicit instead of hiding it behind extra layers.
- For background work, I used FastAPI `BackgroundTasks` to simulate the kind of delayed work the brief mentions.
- I kept the database design close to the requirement: candidates, assessment briefs, submissions, reviews, audit logs, and reviewer users.
- I added a simple rate limiter because the brief specifically calls out abuse prevention.
- I seeded predictable sample users and data so the reviewer can test the app quickly.

## Why the implementation is simple

This is a work sample, so I focused on the pieces that matter most for the brief:

- clear request/response flow
- database structure and relationships
- working auth and permission checks
- audit logging
- tests
- docs

I intentionally avoided extra services or unnecessary complexity.

## Tests

Run the test suite with:

```powershell
pytest -q
```

The tests currently cover:

- health check
- candidate brief fetch
- invalid token handling
- candidate submission and duplicate blocking
- reviewer permission checks
- audit log access for HR

## Migrations and rollback

- Create new migrations with Alembic when the schema changes.
- Apply them with `alembic upgrade head`.
- If something goes wrong in development, rollback by stepping back one migration with `alembic downgrade -1`.

## Handling 50,000 applicants

If the number of applicants grows, I would keep the list endpoints efficient by:

- using indexes on filtering columns
- keeping the query joins narrow
- avoiding N+1 query patterns
- adding pagination
- moving long-running work to a background queue later if the app grows beyond a simple work sample

## Deployment notes

- Keep secrets in environment variables, not in Git.
- Use PostgreSQL for the real run.
- Turn off debug/reload in production.
- Keep logs and database backups in place.
- If this were a real product, I would add stronger password handling and a proper token refresh flow.

## What I would improve with more time

- better password hashing and auth hardening
- pagination on list endpoints
- proper async job queue for background work
- cleaner test database isolation
- a small seed/fixture layer for even more predictable tests

# Logistics & Fleet Management System

FastAPI + SQLAlchemy + SQLite/PostgreSQL + JWT.

## Run

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # Linux/macOS

uvicorn app.main:app --reload
```

Open Swagger: http://127.0.0.1:8000/docs

## Roles

- Admin
- Fleet Manager
- Driver

## Workflow

1. Register
2. Login using Swagger's OAuth2 form (`username` = registered email)
3. Click **Authorize** and paste/use the bearer token
4. Add Vehicle
5. Add Driver
6. Create Trip
7. Start Trip
8. Add Tracking
9. Complete Trip
10. Add Fuel
11. Create/Start/Complete Maintenance
12. View Dashboard/Reports as Admin

## Important

For an assignment/demo, the register endpoint accepts a role. In a production application, Admin role creation should be restricted to an existing Admin.

SQLite is used by default. PostgreSQL can be used by changing `DATABASE_URL` in `.env`.

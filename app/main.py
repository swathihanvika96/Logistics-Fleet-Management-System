from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.database import Base, engine
from app import models
from app.routes import auth, dashboard, drivers, fuel, maintenance, tracking, trips, vehicles

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Logistics & Fleet Management System",
    version="1.0.0",
    description="Fleet, drivers, trips, fuel, maintenance and delivery tracking API.",
)


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    return JSONResponse(
        status_code=409,
        content={"detail": "Database constraint violation. Check unique fields and references."},
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    import traceback

    traceback.print_exc()

    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)},
    )


app.include_router(auth.router)
app.include_router(vehicles.router)
app.include_router(drivers.router)
app.include_router(trips.router)
app.include_router(fuel.router)
app.include_router(maintenance.router)
app.include_router(tracking.router)
app.include_router(dashboard.router)


@app.get("/")
def root():
    return {"message": "Logistics & Fleet Management API is running"}

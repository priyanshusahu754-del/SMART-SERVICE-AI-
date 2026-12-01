from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes import analytics, analyze, dashboard, escalations, queries, scenarios, settings
from app.core.config import get_settings
from app.database.seed import seed_database
from app.database.session import Base, SessionLocal, engine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("smartservice.main")

app_settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables and seed demo data on startup."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="SmartService AI API",
    description="Intelligent Customer Service Solution Selector REST API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=app_settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.error("Database error occurred: %s", type(exc).__name__)
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"detail": "A database error occurred. Please verify database connectivity and try again."},
    )


@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "app": app_settings.APP_NAME,
        "ai_key_configured": app_settings.has_ai_key,
    }


api_prefix = app_settings.API_PREFIX
app.include_router(analyze.router, prefix=api_prefix)
app.include_router(dashboard.router, prefix=api_prefix)
app.include_router(queries.router, prefix=api_prefix)
app.include_router(escalations.router, prefix=api_prefix)
app.include_router(analytics.router, prefix=api_prefix)
app.include_router(scenarios.router, prefix=api_prefix)
app.include_router(settings.router, prefix=api_prefix)

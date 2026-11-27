import logging
from fastapi import FastAPI
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.models import entities  # noqa: F401 - registers SQLAlchemy models
from app.api.routes import analytics, datasets, health, transactions

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO),
                    format="%(asctime)s %(levelname)s %(name)s %(message)s")
Base.metadata.create_all(bind=engine)
app = FastAPI(title=settings.app_name, version="1.0.0", description="Team dataset validation, storage and analytics service")
app.include_router(health.router)
app.include_router(datasets.router)
app.include_router(transactions.router)
app.include_router(analytics.router)


@app.get("/")
def root():
    return {"service": settings.app_name, "version": "1.0.0", "docs": "/docs", "health": "/health"}

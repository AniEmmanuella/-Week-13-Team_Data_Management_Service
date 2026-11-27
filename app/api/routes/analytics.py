from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.security import require_api_token
from app.db.session import get_db
from app.services.analytics import build_summary

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"], dependencies=[Depends(require_api_token)])


@router.get("/summary")
def analytics_summary(db: Session = Depends(get_db)):
    return build_summary(db)

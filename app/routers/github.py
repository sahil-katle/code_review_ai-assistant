from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models
from ..config import settings

router = APIRouter()

@router.post("/webhook")
async def github_webhook(request: Request, db: Session = Depends(get_db)):
    if not settings.GITHUB_TOKEN:
        raise HTTPException(status_code=400, detail="GITHUB_TOKEN not configured.")
    payload = await request.json()
    # Minimal placeholder — in real use, fetch PR diff with PyGitHub and enqueue a review.
    review = models.Review(source="github", status="completed", summary="Received GitHub webhook; PR review stub stored.")
    db.add(review)
    db.commit()
    db.refresh(review)
    return {"review_id": review.id, "note": "Webhook received (demo). Implement PR diff fetch for production."}

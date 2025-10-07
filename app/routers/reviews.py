import io, zipfile, os, tempfile, subprocess, json, re
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models
from ..schemas import ReviewOut, FindingOut
from ..services.analyzers.heuristics import run_heuristics
from ..services.analyzers.llm import llm_summary

router = APIRouter()

def _safe_extract(zip_bytes: bytes, dest_dir: str):
    # Basic safe extraction for demo
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        for member in z.namelist():
            if ".." in member or member.startswith("/"):
                continue
            z.extract(member, dest_dir)

def _run_ruff(path: str) -> list[dict]:
    try:
        # Run ruff as a subprocess and parse JSON
        result = subprocess.run(["ruff", "check", path, "--output-format=json"], capture_output=True, text=True, check=False)
        if result.stdout.strip():
            return json.loads(result.stdout)
        return []
    except Exception:
        return []

@router.post("/upload", response_model=ReviewOut)
async def upload_archive(archive: UploadFile = File(...), db: Session = Depends(get_db)):
    if not archive.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Please upload a .zip archive of your repository or files.")
    tempdir = tempfile.mkdtemp(prefix="review_")
    content = await archive.read()
    _safe_extract(content, tempdir)

    # 1) Static analysis via ruff
    ruff_findings = _run_ruff(tempdir)

    # 2) Custom heuristics
    heuristics_findings = run_heuristics(tempdir)

    # 3) Store review + findings
    review = models.Review(source="upload", status="completed")
    db.add(review)
    db.flush()

    def add_finding(file_path, line, severity, rule, message):
        f = models.Finding(review_id=review.id, file_path=file_path, line=line, severity=severity, rule=rule, message=message)
        db.add(f)

    # Parse ruff output
    for item in ruff_findings:
        add_finding(
            file_path=item.get("filename", ""),
            line=item.get("location", {}).get("row"),
            severity="warn" if str(item.get("code","")).startswith("E") else "info",
            rule=item.get("code", "RUFF"),
            message=item.get("message", ""),
        )

    # Add heuristic findings
    for h in heuristics_findings:
        add_finding(h["file_path"], h.get("line"), h["severity"], h["rule"], h["message"])

    db.commit()
    db.refresh(review)

    # 4) LLM summary (optional)
    review.summary = await llm_summary(db, review.id)
    db.commit()
    db.refresh(review)
    return review

@router.get("/{review_id}", response_model=ReviewOut)
def get_review(review_id: int, db: Session = Depends(get_db)):
    review = db.get(models.Review, review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review

@router.get("/{review_id}/findings", response_model=list[FindingOut])
def list_findings(review_id: int, db: Session = Depends(get_db)):
    review = db.get(models.Review, review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review.findings

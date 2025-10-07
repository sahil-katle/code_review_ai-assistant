from sqlalchemy.orm import Session
from ..config import settings
from .. import models

# Optional OpenAI integration — summarized findings using an LLM if configured.
# Falls back to a deterministic summary when API key is not set.

async def llm_summary(db: Session, review_id: int) -> str:
    review = db.get(models.Review, review_id)
    if not review:
        return ""

    # Build a compact prompt from top findings
    top = []
    for f in review.findings[:20]:
        top.append(f"[{f.severity.upper()}] {f.file_path}:{f.line or 0} {f.rule} — {f.message}")
    prompt = "Summarize key issues and suggested improvements for a codebase:\n" + "\n".join(top)

    if not settings.OPENAI_API_KEY:
        # Deterministic fallback
        severities = [f.severity for f in review.findings]
        errors = severities.count("error")
        warns = severities.count("warn")
        infos = severities.count("info")
        return (f"Summary (offline): {errors} errors, {warns} warnings, {infos} infos detected. "
                f"Address plaintext secrets, bare exceptions, and large files; add docstrings and triage TODOs.")

    try:
        # Lazy import to avoid dependency when not configured
        from openai import OpenAI
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        model = settings.MODEL_NAME or "gpt-4o-mini"

        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role":"system","content":"You are a senior code reviewer. Be concise and constructive."},
                {"role":"user","content":prompt},
            ],
            temperature=0.2,
        )
        return resp.choices[0].message.content
    except Exception:
        return "Summary (LLM failed): falling back to static advice — prioritize secrets handling, specific exceptions, and documentation."

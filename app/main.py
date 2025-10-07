from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .database import init_db
from .routers import reviews, github

app = FastAPI(title="AI Code Review Assistant", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(reviews.router, prefix="/reviews", tags=["reviews"])
app.include_router(github.router, prefix="/github", tags=["github"])

@app.on_event("startup")
async def startup_event():
    init_db()

@app.get("/", tags=["root"])
def root():
    return {"service": "ai-code-review-assistant", "llm_enabled": bool(settings.OPENAI_API_KEY)}

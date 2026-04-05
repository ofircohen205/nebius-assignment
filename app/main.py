from fastapi import FastAPI
from app.api.endpoints import router as summarize_router
from app.api.exceptions import setup_exception_handlers

app = FastAPI(title="GitHub Repository Summarizer API")

app.include_router(summarize_router)
setup_exception_handlers(app)

@app.get("/health")
async def health_check():
    return {"status": "ok"}

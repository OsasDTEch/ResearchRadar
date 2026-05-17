# main.py

import logging
from fastapi import FastAPI
from routes.upload import router as research_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)

app = FastAPI(title="ResearchRadar", version="1.0.0")
app.include_router(research_router)


@app.get("/health")
def health():
    return {"status": "ok"}
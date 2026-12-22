from fastapi import FastAPI
from app.db import init_db, search_jobs

app = FastAPI(title="PakJobs AI")
init_db()   # make sure the table exists when the server starts


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/jobs")
def jobs(q: str = "", limit: int = 50):
    """Example: /jobs?q=computer&limit=10"""
    return search_jobs(q, limit)
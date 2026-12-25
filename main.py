import json
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
import redis

app = FastAPI()
r = redis.Redis(host="localhost", port=6379, decode_responses=True)
SECRET_KEY = "my-dev-secret"

class BugReport(BaseModel):
    delivery_id: str
    repo_name: str
    error_message: str

@app.get("/")
def home():
    return {"message": "My AI project is alive!"}

@app.post("/webhook")
def receive_bug(report: BugReport, x_secret_key: str | None = Header(default=None)):
    if x_secret_key != SECRET_KEY:
        raise HTTPException(status_code=401, detail="Wrong secret key")

    # Save delivery_id in Redis for 24 hours; returns None if already seen
    is_new = r.set(f"seen:{report.delivery_id}", "1", nx=True, ex=86400)
    if not is_new:
        return {"status": "duplicate_ignored", "id": report.delivery_id}

    # Push the bug onto the ticket line (a Redis list)
    r.rpush("bug_queue", json.dumps(report.model_dump()))
    return {"status": "queued", "id": report.delivery_id}
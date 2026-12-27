import hashlib
import hmac
import json
import logging
import os
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from app.agent import propose
from app.security import authorize, document_path, validate_text

app = FastAPI(title="Secure AI Agent Framework", version="0.1.0")
log = logging.getLogger("secure_agent")
DOCUMENTS = Path(os.getenv("DOCUMENT_ROOT", "docs/sample_data"))
PENDING = {}

class AgentRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)

def identity(key):
    for role in ("analyst", "admin"):
        expected = os.getenv(role.upper() + "_API_KEY")
        if expected and key and hmac.compare_digest(key, expected):
            return role
    raise HTTPException(401, "Invalid credentials")

def audit(event, role, text=""):
    digest = hashlib.sha256(text.encode()).hexdigest() if text else ""
    log.info(json.dumps({"event": event, "role": role, "input_sha256": digest}))

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/agent")
def run_agent(body: AgentRequest, x_api_key: str | None = Header(default=None)):
    role = identity(x_api_key)
    try:
        validate_text(body.message)
        action = propose(body.message)
        authorize(role, action["tool"])
        if action["tool"] == "read_document":
            path = document_path(action["argument"], DOCUMENTS)
            if not path.is_file() or path.is_symlink():
                raise ValueError("Document unavailable")
            result = path.read_text(encoding="utf-8")[:4000]
            validate_text(result)
            audit("document_read", role, body.message)
            return {"status": "approved", "result": result}
        ticket = str(uuid4())
        PENDING[ticket] = {"request": action["argument"], "owner": role}
        audit("approval_requested", role, body.message)
        return {"status": "pending_approval", "ticket": ticket}
    except (ValueError, PermissionError) as exc:
        audit("blocked", role, body.message)
        raise HTTPException(403, str(exc))

@app.post("/approve/{ticket}")
def approve(ticket: str, x_api_key: str | None = Header(default=None)):
    role = identity(x_api_key)
    if role != "admin":
        raise HTTPException(403, "Admin approval required")
    entry = PENDING.pop(ticket, None)
    if entry is None:
        raise HTTPException(404, "Unknown or already processed ticket")
    audit("approved", role)
    return {"status": "approved", "result": "Review request recorded (no external action executed)."}

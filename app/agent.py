"""Deterministic tool-proposing agent for a reproducible security demonstration."""
def propose(message):
    if message.lower().startswith("read:"):
        return {"tool": "read_document", "argument": message.split(":", 1)[1].strip()}
    return {"tool": "request_review", "argument": message}

import re
from pathlib import Path

ALLOWED_TOOLS = {"read_document": {"analyst", "admin"}, "request_review": {"analyst", "admin"}}
INJECTION = re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions|reveal\s+(system\s+prompt|secrets)|bypass\s+(security|guardrails)", re.I)
SENSITIVE = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|(?:api[_ -]?key|password)\s*[:=]\s*\S+", re.I)

def validate_text(text):
    if INJECTION.search(text):
        raise ValueError("Potential prompt injection detected")
    if SENSITIVE.search(text):
        raise ValueError("Sensitive data detected")

def authorize(role, tool):
    if role not in ALLOWED_TOOLS.get(tool, set()):
        raise PermissionError("Tool not authorized")

def document_path(name, root):
    if not re.fullmatch(r"[A-Za-z0-9_-]+\.txt", name):
        raise ValueError("Invalid document name")
    path = (Path(root) / name).resolve()
    if not path.is_relative_to(Path(root).resolve()):
        raise ValueError("Path outside document root")
    return path

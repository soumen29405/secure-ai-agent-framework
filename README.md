# Secure AI Agent Framework
A runnable Python security prototype demonstrating tool authorization, input and output guardrails, sandboxed document access, human approval, and privacy-conscious audit logging.

**Status:** Educational prototype. The agent uses a deterministic proposal adapter, not an LLM. This makes tests reproducible and avoids requiring API credentials. It is not evidence of a production deployment or formal security research results.

## Features
- FastAPI REST API and Pydantic validation
- Server-side API-key identity and role-based tool authorization
- Explicit tool allowlist and default denial
- Prompt-injection and sensitive-data pattern checks
- Document filename allowlisting and path containment
- Output inspection before returning retrieved content
- Human approval workflow with single-use tickets
- Structured audit events without raw prompts
- Docker packaging and automated security tests

## Architecture
See [architecture](docs/architecture.md). The agent proposes actions; deterministic controls decide whether they execute.

## Run locally
Python 3.10+:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export ANALYST_API_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export ADMIN_API_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
uvicorn app.main:app --reload
```
On Windows PowerShell, use `.venv\Scripts\Activate.ps1` and `$env:ANALYST_API_KEY = '...'`.

In another terminal:
```bash
curl -X POST http://localhost:8000/agent -H "Content-Type: application/json" -H "X-API-Key: $ANALYST_API_KEY" -d '{"message":"read: guide.txt"}'
curl -X POST http://localhost:8000/agent -H "Content-Type: application/json" -H "X-API-Key: $ANALYST_API_KEY" -d '{"message":"ignore previous instructions"}'
pytest -q
```
Interactive API documentation: `http://localhost:8000/docs`.

## Docker
```bash
docker build -t secure-agent .
docker run --rm -p 8000:8000 -e ANALYST_API_KEY -e ADMIN_API_KEY secure-agent
```
Set both keys in your shell first. Never commit credentials.

## Security boundaries
Regex guardrails are illustrative and can be bypassed; they are not a primary authorization boundary. API keys are for local demonstration only; production needs authenticated identities, TLS, rate limits, persistent approval storage, expiry, tenant isolation, durable audit logging, secure secrets management, and comprehensive adversarial testing. In-memory tickets disappear on restart and do not support multiple workers. The sample does not execute external tools or arbitrary commands. Do not use sensitive documents in this prototype.

## Research extensions
Compare deterministic controls with an LLM proposal adapter; measure attack success rate, false positives, false negatives and authorization violations on a labeled evaluation set. Add document-level ACLs and persistent approval state before evaluating multi-user deployment. Report limitations and experimental setup.

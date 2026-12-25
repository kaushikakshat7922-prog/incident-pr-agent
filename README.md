# Autonomous Incident-Response & PR Agent

An event-driven, human-in-the-loop AI debugging agent that listens for bug alerts, queues them reliably, inspects failing code via a custom MCP server, proposes schema-validated fixes with LangGraph, and waits for human approval before modifying files.

## Architecture
`FastAPI Webhook` (Secret + Idempotency) → `Redis Queue` (3-Retry + DLQ) → `Worker` → `LangGraph Agent` (`MCP Tools` + `interrupt()` Gate) → `Human Approval` → `pytest Verification`

## Key Features
- **Reliable Ingestion:** FastAPI webhook receiver with secret validation and Redis-backed 24-hour idempotency (`SET NX EX`).
- **Fault Tolerance:** Redis queue with a background worker implementing 3-attempt retries and a Dead-Letter Queue (`failed_bugs`).
- **Safe Tool Layer (MCP):** Custom `FastMCP` server exposing path-sandboxed `read_repo_file`, `apply_fix`, `list_repo_files`, and `run_pytest` tools.
- **Structured AI & Human-in-the-Loop:** LangGraph state machine using Gemini (`ProposedFix` Pydantic schema) and `interrupt()` checkpointing to pause execution until approved.

## Benchmark Results
- **Bugs Tested:** 5 seeded Python unit-test failures
- **Fix Pass Rate:** X/5 (XX%) verified via `pytest`
- **Avg. Diagnosis Time:** ~X.Xs per incident

## How to Run Locally
1. Start Redis in WSL: `sudo service redis-server start`
2. Activate venv & install deps: `pip install fastapi uvicorn redis fastmcp pytest langgraph langchain-google-genai pydantic`
3. Set API key: `$env:GOOGLE_API_KEY="your-key"`
4. Start API: `uvicorn main:app --reload`
5. Start Worker: `python worker.py`
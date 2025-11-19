# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Web-based chat application using Amazon Bedrock (Claude models) with a 3-container architecture: React frontend, FastAPI backend, and PostgreSQL database.

## Architecture

### 3-Container Setup
```
frontend (Port 80)    →  React SPA + Python HTTP server (aiohttp)
                      →  Reverse proxy for /api/*, /docs
backend (Port 5000)   →  FastAPI + Bedrock integration
postgres (Port 5432)  →  PostgreSQL (prepared for future use)
```

### Key Components

**Frontend Container (`frontend/`)**
- Python 3.10 + aiohttp HTTP server (`server.py`)
- Serves pre-built React app from `dist/` directory
- Reverse proxies `/api/*`, `/docs`, `/openapi.json` to backend
- SPA fallback routing for client-side navigation

**Backend Container (`backend/`)**
- FastAPI with Pydantic models for type safety
- `BedrockClient` class handles AWS Bedrock API calls
- In-memory conversation storage: `conversation_history = {session_id: [messages]}`
- Auto-generated API docs at `/docs` (Swagger UI)

**Conversation Flow**
1. Messages stored with timestamp: `{"role": "user/assistant", "content": "...", "timestamp": "..."}`
2. When calling Bedrock, timestamps are stripped (only `role` and `content` sent)
3. Full conversation history sent with each request for context
4. Sessions lost on restart (PostgreSQL prepared for persistence)

### Netskope Environment Constraints

This environment uses Netskope transparent proxy, requiring special handling:

**Docker Image Pull Issue**: Nginx/Node images cannot be pulled directly due to SSL interception
**Solution**: Use Python base image with Netskope certificate embedded in Dockerfile

All Dockerfiles must include certificate before package installation:
```dockerfile
COPY netskope.crt /usr/local/share/ca-certificates/netskope.crt
RUN apt-get update && apt-get install -y ca-certificates && update-ca-certificates
ENV PIP_CERT=/etc/ssl/certs/ca-certificates.crt
ENV REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
RUN pip install ...  # Must come AFTER certificate setup
```

## Tool Usage Guidelines

### MCP Tools Priority

When multiple tools can accomplish the same task, **always prioritize MCP tools over bash commands**:

**GitHub Operations**
- ✅ Use `mcp__github__github_create_pull_request` for creating PRs
- ✅ Use `mcp__github__github_get_pull_requests` for listing PRs
- ✅ Use `mcp__github__github_get_issue` for fetching issue details
- ✅ Use `mcp__github__github_search_repositories` for repo search
- ❌ Avoid `gh pr create`, `gh pr list`, `gh issue view` bash commands

**Jira Operations**
- ✅ Use `mcp__jira__jira_get_issue` for fetching issue details
- ✅ Use `mcp__jira__jira_search_issues` for searching issues
- ✅ Use `mcp__jira__jira_create_issue` for creating issues
- ❌ Avoid any Jira CLI bash commands

**Reasoning:**
- MCP tools provide structured, type-safe APIs
- Better error handling and validation
- Consistent with Claude Code best practices
- More reliable and maintainable

**When to Use Bash Commands:**
- Git operations (commit, push, branch management, status, diff, log)
- Docker operations (compose, logs, restart, ps)
- Build commands (npm, pip, maven)
- File system operations not covered by MCP (find, ls, etc.)

## Development Commands

### Docker (Production)

```bash
# Build React frontend first (required before Docker build)
cd frontend && npm run build

# Start all containers
docker compose up -d --build

# View logs
docker compose logs frontend --tail=30
docker compose logs backend --tail=30
docker compose logs postgres --tail=20

# Restart containers
docker compose restart

# Stop and remove
docker compose down

# Remove PostgreSQL data volume
docker volume rm chat-app_postgres_data
```

### Local Development

**Backend (FastAPI)**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure .env file (see Environment Configuration)
cp .env.example .env

# Run with hot reload
uvicorn app:app --reload --host 0.0.0.0 --port 5000

# Access API docs: http://localhost:5000/docs
```

**Frontend (React)**
```bash
cd frontend
npm install
npm run dev  # Starts Vite dev server on port 5173

# Build for production
npm run build  # Output to dist/
```

## Environment Configuration

Create `backend/.env`:
```
AWS_REGION=ap-northeast-1
AWS_ACCESS_KEY_ID=<your-key>
AWS_SECRET_ACCESS_KEY=<your-secret>
BEDROCK_MODEL_ID=jp.anthropic.claude-sonnet-4-5-20250929-v1:0
```

**Security**: `.env` and `*.crt` files are git-ignored. Never commit these.

## Docker Build Context

`docker-compose.yml` uses different contexts per service:

- **frontend**: `context: ./frontend` - needs access to `dist/` and `server.py`
- **backend**: `context: .` (root) - needs access to both `backend/` and `frontend/` (for legacy reasons, can be optimized)
- **postgres**: `context: ./postgres` - needs `Dockerfile` and `netskope.crt`

## API Endpoints

### POST `/api/chat`
```json
Request:  {"message": "user question", "session_id": "optional-uuid"}
Response: {"response": "AI answer", "session_id": "uuid"}
```
- Generates new session_id if not provided
- Stores conversation in `conversation_history[session_id]`

### GET `/api/history/{session_id}`
Returns conversation history with timestamps as JSON array

### DELETE `/api/clear/{session_id}`
Clears session from memory (safe for non-existent sessions)

### GET `/health`
Health check endpoint returning `{"status": "healthy"}`

### GET `/docs`
FastAPI auto-generated Swagger UI (proxied through frontend)

## Frontend Development

**Tech Stack**: React 18, Vite, Vanilla CSS

**Key Components**:
- `App.jsx` - Main container with state management
- `ChatMessage.jsx` - Individual message display
- `ChatInput.jsx` - Input form with submission handling

**Build Process**:
1. `npm run build` creates optimized production bundle in `dist/`
2. Dockerfile copies `dist/` to container
3. `server.py` serves static files and proxies API requests

## Common Issues

### Frontend Build Required Before Docker
**Problem**: Docker build fails with "COPY dist /" error
**Solution**: Run `npm run build` in frontend directory before `docker compose up --build`

### Port Conflicts
**Problem**: "port already in use" error
**Solution**:
```bash
docker compose down
# Check for processes on port 80 or 5000
sudo lsof -i :80
sudo lsof -i :5000
```

### Netskope Certificate Errors
**Problem**: `SSL: CERTIFICATE_VERIFY_FAILED` during pip install in Docker
**Solution**: Ensure `netskope.crt` exists in correct directory and is copied BEFORE package installation in Dockerfile

### Proxy Errors (502 Bad Gateway)
**Problem**: Frontend can't reach backend API
**Solution**:
- Check backend container is running: `docker compose ps`
- Verify backend logs: `docker compose logs backend`
- Ensure backend container name is `chat-app-backend` (used in `server.py` proxy)

## Future Implementation Notes

### PostgreSQL Integration
Currently prepared but not connected:
- Credentials: `chatapp` / `chatuser` / `chatpass`
- Port: 5432
- Volume: `postgres_data` for persistence
- Would require SQLAlchemy models and session migration from in-memory storage

### Streaming Responses
Use `bedrock_client.invoke_model_with_response_stream()` with Server-Sent Events (SSE) in FastAPI

### React State Management
Consider adding Redux/Zustand when implementing:
- Multiple conversation sessions
- User authentication
- Persistent UI preferences

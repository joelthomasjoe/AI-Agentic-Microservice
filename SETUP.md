# Setup Instructions

## Option 1: Run Locally (Without Docker)

### Prerequisites
- Python 3.11+
- Ollama installed locally

### Steps

1. **Install Ollama** (if not already installed):
   ```powershell
   # Download from https://ollama.com/download/windows
   # Or use winget:
   winget install Ollama.Ollama
   ```

2. **Start Ollama service**:
   ```powershell
   ollama serve
   ```
   (Keep this terminal open)

3. **Pull the model** (in a new terminal):
   ```powershell
   ollama pull llama3.2:3b-instruct
   ```

4. **Install Python dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

5. **Start the FastAPI service**:
   ```powershell
   uvicorn app:app --host 0.0.0.0 --port 8000 --reload
   ```

6. **Test the service**:
   ```powershell
   python test_api.py
   ```

## Option 2: Run with Docker

### Prerequisites
- Docker Desktop for Windows installed

### Steps

1. **Install Docker Desktop**:
   - Download from: https://www.docker.com/products/docker-desktop/
   - Install and restart your computer
   - Make sure Docker Desktop is running

2. **Start the services**:
   ```powershell
   docker-compose up --build
   ```

3. **Test the service**:
   ```powershell
   python test_api.py
   ```

## Verify Installation

Once running, test the endpoints:

```powershell
# Health check
curl http://localhost:8000/health

# Simple chat
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d '{\"message\": \"Hello!\"}'

# Agentic query
curl -X POST http://localhost:8000/agent -H "Content-Type: application/json" -d '{\"message\": \"Calculate 10 * 5\"}'
```



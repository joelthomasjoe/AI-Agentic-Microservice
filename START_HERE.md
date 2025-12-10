# Quick Start Guide - Manual Steps

Since PowerShell execution policy is restricted, follow these manual steps:

## Step 1: Add Ollama to PATH (if needed)

If `ollama` command doesn't work, you may need to:
1. Restart your terminal/PowerShell after installing Ollama
2. Or add Ollama to your PATH manually

Common Ollama installation locations:
- `C:\Users\<YourUsername>\AppData\Local\Programs\Ollama\`
- `C:\Program Files\Ollama\`

## Step 2: Start Ollama Service

Open a **new PowerShell terminal** and run:
```powershell
ollama serve
```
Keep this terminal open - Ollama needs to keep running.

## Step 3: Pull the Model

Open **another PowerShell terminal** (keep the first one running) and run:
```powershell
ollama pull llama3.2:3b-instruct
```

This will download the model (about 2GB). Wait for it to complete.

## Step 4: Install Python Dependencies

In the same terminal (or a new one):
```powershell
pip install -r requirements.txt
```

## Step 5: Start the FastAPI Service

```powershell
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

## Step 6: Test the Service

Open a **new terminal** and run:
```powershell
python test_api.py
```

Or test manually:
```powershell
# Health check
curl http://localhost:8000/health

# Test agent
curl -X POST http://localhost:8000/agent -H "Content-Type: application/json" -d '{\"message\": \"Calculate 10 * 5\"}'
```

## Troubleshooting

**If Ollama command not found:**
- Restart your terminal/PowerShell
- Or use full path: `C:\Users\<YourUsername>\AppData\Local\Programs\Ollama\ollama.exe`

**If port 8000 is in use:**
- Change the port in the uvicorn command: `--port 8001`

**If Ollama service won't start:**
- Make sure no other Ollama instance is running
- Check if port 11434 is available



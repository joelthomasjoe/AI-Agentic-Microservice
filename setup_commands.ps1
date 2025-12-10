# Setup Commands - Copy and paste these into PowerShell
# Run each section in separate terminals as needed

# ============================================
# TERMINAL 1: Start Ollama Service
# ============================================
# Run this command and keep the terminal open:
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" serve

# ============================================
# TERMINAL 2: Pull Model and Setup
# ============================================
# Run these commands one by one:

# Pull the model (this will take a few minutes)
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" pull llama3.2:3b-instruct

# Install Python dependencies
pip install -r requirements.txt

# Start the FastAPI service
uvicorn app:app --host 0.0.0.0 --port 8000 --reload

# ============================================
# TERMINAL 3: Test the Service
# ============================================
# After the service is running, test it:
python test_api.py



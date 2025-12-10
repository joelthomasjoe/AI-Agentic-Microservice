#!/bin/bash
set -e

echo "Waiting for Ollama to be ready..."
max_attempts=30
attempt=0

while [ $attempt -lt $max_attempts ]; do
    if curl -f http://ollama:11434/api/tags > /dev/null 2>&1; then
        echo "Ollama is ready!"
        break
    fi
    attempt=$((attempt + 1))
    echo "Waiting for Ollama... ($attempt/$max_attempts)"
    sleep 2
done

if [ $attempt -eq $max_attempts ]; then
    echo "Ollama failed to start"
    exit 1
fi

echo "Pulling llama3.2:3b-instruct model..."
curl -X POST http://ollama:11434/api/pull -d '{"name": "llama3.2:3b-instruct"}'

echo "Starting FastAPI service..."
exec uvicorn app:app --host 0.0.0.0 --port 8000 --reload



# Agentic Microservice with Ollama

A low-latency agentic microservice that runs an open-source LLM (Llama 3.2 3B Instruct) via Ollama, optimized for CPU-only execution. This service implements a ReAct-style agent loop with dynamic tool calling capabilities.

## Features

- **🌐 Modern Web Interface**: Beautiful, responsive UI for interacting with the agent
- **Low-latency Agentic Microservice**: FastAPI-based service optimized for CPU execution
- **Dynamic Tool Calling**: ReAct-style agent loop with external tool integration
- **Three Working Tools**:
  - `get_github_user`: Mock GitHub API for user information and repositories
  - `get_weather`: Mock weather lookup service
  - `calculator`: Mathematical expression evaluator
- **Streaming Support**: Real-time streaming responses via Server-Sent Events (SSE)
- **Docker Containerization**: Complete Docker setup for easy deployment
- **Production Ready**: Environment-based configuration, error handling, and deployment guides

## Architecture

The service uses Ollama's built-in function calling capabilities with JSON mode and grammar enforcement. The agent follows a ReAct (Reasoning + Acting) pattern:

1. **Think**: The LLM reasons about the task
2. **Act**: The LLM decides which tool to use (if any)
3. **Observe**: Tool results are fed back to the LLM
4. **Respond**: The LLM provides the final answer

## CPU Optimization

The service is optimized for CPU-only execution with:
- `num_thread`: Set to 4 (adjust based on CPU cores)
- `num_keep`: Set to 4 for efficient context management
- Efficient prompt engineering to minimize token usage

## Quick Start

### Prerequisites

- Python 3.11+
- Ollama installed locally OR Docker Desktop
- At least 4GB RAM available
- CPU with 4+ cores recommended

### Option 1: Run Locally (Recommended for Windows)

**Windows Setup:**

1. Install Ollama:
   - Download from: https://ollama.com/download/windows
   - Or use: `winget install Ollama.Ollama`

2. Start Ollama (in one terminal):
   ```powershell
   ollama serve
   ```

3. Pull the model (in another terminal):
   ```powershell
   ollama pull llama3.2:3b-instruct
   ```

4. Install Python dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

5. Start the FastAPI service:
   ```powershell
   uvicorn app:app --host 0.0.0.0 --port 8000 --reload
   ```

6. **Open your browser** and navigate to:
   ```
   http://localhost:8000
   ```
   You'll see a beautiful web interface to interact with the agent!

**Linux/Mac Setup:**

1. Install Ollama:
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ```

2. Pull the model:
   ```bash
   ollama pull llama3.2:3b-instruct
   ```

3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Start the service:
   ```bash
   uvicorn app:app --host 0.0.0.0 --port 8000
   ```

### Option 2: Run with Docker

1. Install Docker Desktop (if not installed):
   - Windows: https://www.docker.com/products/docker-desktop/
   - Make sure Docker Desktop is running

2. Start the services:
   ```bash
   docker-compose up --build
   ```

This will:
- Start Ollama service and pull the Llama 3.2 3B model
- Start the FastAPI microservice
- Make the service available at `http://localhost:8000`

For detailed setup instructions, see [SETUP.md](SETUP.md).

## Web Interface

The application includes a modern, responsive web interface accessible at `http://localhost:8000`. Features include:

- **Real-time chat interface** with the AI agent
- **Visual tool call indicators** showing which tools are being used
- **Streaming responses** for real-time feedback
- **Example queries** to get started quickly
- **System status monitoring** with connection indicators
- **Clean, modern UI** with gradient design

## API Endpoints

### `GET /`
Service information and available endpoints.

### `GET /health`
Health check endpoint. Returns service status and Ollama connection status.

### `POST /chat`
Simple chat endpoint without agentic capabilities.

**Request:**
```json
{
  "message": "What is the capital of France?",
  "stream": false
}
```

**Response:**
```json
{
  "response": "The capital of France is Paris."
}
```

### `POST /agent`
Agentic endpoint with ReAct-style tool calling.

**Request:**
```json
{
  "message": "What's the weather in New York and how many repositories does user 'octocat' have?",
  "stream": false,
  "max_iterations": 10
}
```

**Response:**
```json
{
  "response": "The weather in New York is 22°C and sunny. User 'octocat' has 3 public repositories.",
  "iterations": 3,
  "conversation_history": [...]
}
```

## Streaming Responses

Both endpoints support streaming by setting `"stream": true`. The response will be a Server-Sent Events (SSE) stream.

For `/agent` endpoint, streaming provides:
- `iteration`: Current iteration number
- `thinking`: LLM reasoning chunks
- `thought`: Complete thought process
- `tool_call`: Tool being called with inputs
- `tool_result`: Tool execution results
- `final_answer`: Final response to the user

Example streaming request:
```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{"message": "Calculate 25 * 4 and get weather for London", "stream": true}'
```

## Available Tools

### `get_github_user(username: str)`
Returns mock GitHub user information and public repositories.

**Example:**
```json
{
  "username": "octocat",
  "name": "Octocat",
  "bio": "Software developer passionate about AI and open source",
  "followers": 150,
  "following": 75,
  "public_repos": 3,
  "repositories": [...]
}
```

### `get_weather(city: str)`
Returns mock weather information for a city.

**Example:**
```json
{
  "city": "New York",
  "temperature": "22°C",
  "condition": "Sunny",
  "humidity": "65%",
  "wind_speed": "15 km/h"
}
```

### `calculator(expression: str)`
Evaluates mathematical expressions safely.

**Example:**
```json
{
  "expression": "25 * 4",
  "result": 100,
  "formatted": "25 * 4 = 100"
}
```

## Example Usage

### Using curl

**Simple chat:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, how are you?"}'
```

**Agentic query:**
```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is 15 * 8, and what is the weather in Tokyo?",
    "stream": false
  }'
```

### Using Python

```python
import requests

# Simple chat
response = requests.post(
    "http://localhost:8000/chat",
    json={"message": "Hello!", "stream": False}
)
print(response.json())

# Agentic query
response = requests.post(
    "http://localhost:8000/agent",
    json={
        "message": "Get weather for Paris and calculate 100 / 4",
        "stream": False
    }
)
print(response.json())
```

## Performance Tuning

For optimal CPU performance, adjust these settings in `app.py`:

- `OLLAMA_NUM_THREAD`: Number of CPU threads (default: 4)
- `OLLAMA_NUM_KEEP`: Number of tokens to keep in context (default: 4)
- `MAX_ITERATIONS`: Maximum agent iterations (default: 10)

## Project Structure

```
.
├── app.py                 # FastAPI application with agent logic
├── requirements.txt       # Python dependencies
├── Dockerfile            # Container definition
├── docker-compose.yml    # Multi-container setup
├── README.md             # This file
└── .gitignore           # Git ignore rules
```

## Technical Details

- **Framework**: FastAPI 0.104.1
- **LLM**: Llama 3.2 3B Instruct via Ollama
- **Tool Calling**: JSON mode with grammar enforcement (Ollama native)
- **Agent Pattern**: ReAct (Reasoning + Acting)
- **Streaming**: Server-Sent Events (SSE)
- **Containerization**: Docker with multi-stage setup

## Portfolio & Resume Highlights

This project demonstrates:

✅ **Full-Stack Development**: FastAPI backend + modern frontend  
✅ **AI/ML Integration**: LLM integration with Ollama, ReAct agent pattern  
✅ **System Design**: Microservice architecture, tool calling, streaming  
✅ **DevOps**: Docker containerization, deployment guides  
✅ **Production Practices**: Error handling, environment config, API design  

### Resume Bullets

1. **Designed and implemented a low-latency Agentic microservice** that runs an open-source LLM (Llama 3.2 3B Instruct) via Ollama, maximizing CPU efficiency for local development.

2. **Developed a dynamic prompt template** allowing the LLM to access and utilize external "tools" (e.g., mock GitHub API, weather lookup, simple calculator) for multi-step reasoning and execution.

3. **Packaged the entire application using Docker**, demonstrating the ability to contribute to a modern, containerized AI development stack.

4. **Built a responsive web interface** with real-time streaming, tool call visualization, and modern UX design for interacting with the AI agent.

5. **Implemented ReAct-style agent loop** with JSON-based tool calling, enabling complex multi-step reasoning and task execution.

## Screenshots

*Add screenshots of your web interface here*

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.


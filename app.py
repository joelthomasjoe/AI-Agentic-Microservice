"""
Agentic Microservice with Ollama
Low-latency agentic workflow using Llama 3.2 3B via Ollama
"""

import json
import re
from typing import Dict, List, Optional, AsyncGenerator
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import httpx
import asyncio
import os

app = FastAPI(title="Ollama Agentic Microservice", version="1.0.0")

# Serve static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
async def root():
    """Serve the web UI"""
    static_file = os.path.join(static_dir, "index.html")
    if os.path.exists(static_file):
        return FileResponse(static_file)
    return {
        "service": "Ollama Agentic Microservice",
        "model": MODEL_NAME,
        "endpoints": ["/chat", "/agent", "/health", "/docs"]
    }

# Ollama configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL_NAME = os.getenv("MODEL_NAME", "llama3.2")  # Use llama3.2 (defaults to 3B instruct)
MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "10"))

# CPU optimization settings
OLLAMA_NUM_THREAD = 4  # Adjust based on CPU cores
OLLAMA_NUM_KEEP = 4    # Keep tokens in context for efficiency


class ChatMessage(BaseModel):
    message: str
    stream: bool = False


class AgentMessage(BaseModel):
    message: str
    stream: bool = False
    max_iterations: int = MAX_ITERATIONS


# Tool definitions
TOOLS = [
    {
        "name": "get_github_user",
        "description": "Get GitHub user information and their public repositories. Returns user profile data and list of repositories.",
        "parameters": {
            "type": "object",
            "properties": {
                "username": {
                    "type": "string",
                    "description": "GitHub username to look up"
                }
            },
            "required": ["username"]
        }
    },
    {
        "name": "get_weather",
        "description": "Get current weather information for a city. Returns temperature, conditions, and forecast.",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "City name to get weather for"
                }
            },
            "required": ["city"]
        }
    },
    {
        "name": "calculator",
        "description": "Evaluate a mathematical expression. Supports basic arithmetic operations.",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression to evaluate (e.g., '2 + 2', '10 * 5')"
                }
            },
            "required": ["expression"]
        }
    }
]


def get_github_user(username: str) -> Dict:
    """Mock GitHub API - returns user info and repositories"""
    # Mock data for demonstration
    mock_repos = [
        {"name": "awesome-project", "stars": 42, "language": "Python"},
        {"name": "cool-app", "stars": 15, "language": "JavaScript"},
        {"name": "data-tools", "stars": 8, "language": "Python"}
    ]
    
    return {
        "username": username,
        "name": f"{username.title()}",
        "bio": "Software developer passionate about AI and open source",
        "followers": 150,
        "following": 75,
        "public_repos": len(mock_repos),
        "repositories": mock_repos
    }


def get_weather(city: str) -> Dict:
    """Mock weather API - returns weather information"""
    # Mock weather data
    import random
    temps = {"New York": 22, "London": 15, "Tokyo": 28, "Paris": 18, "San Francisco": 20}
    temp = temps.get(city, random.randint(10, 30))
    
    conditions = ["Sunny", "Cloudy", "Partly Cloudy", "Rainy", "Clear"]
    condition = random.choice(conditions)
    
    return {
        "city": city,
        "temperature": f"{temp}°C",
        "condition": condition,
        "humidity": f"{random.randint(40, 80)}%",
        "wind_speed": f"{random.randint(5, 20)} km/h"
    }


def calculator(expression: str) -> Dict:
    """Evaluate a mathematical expression safely"""
    try:
        # Sanitize expression - only allow numbers, operators, and spaces
        sanitized = re.sub(r'[^0-9+\-*/().\s]', '', expression)
        result = eval(sanitized)
        return {
            "expression": expression,
            "result": result,
            "formatted": f"{expression} = {result}"
        }
    except Exception as e:
        return {
            "expression": expression,
            "error": str(e),
            "result": None
        }


def execute_tool(tool_name: str, parameters: Dict) -> Dict:
    """Execute a tool and return the result"""
    if tool_name == "get_github_user":
        return get_github_user(parameters.get("username", ""))
    elif tool_name == "get_weather":
        return get_weather(parameters.get("city", ""))
    elif tool_name == "calculator":
        return calculator(parameters.get("expression", ""))
    else:
        return {"error": f"Unknown tool: {tool_name}"}


def create_tool_schema_prompt() -> str:
    """Create a prompt that describes available tools in a format Ollama can understand"""
    tools_desc = "\n".join([
        f"- {tool['name']}: {tool['description']}"
        for tool in TOOLS
    ])
    
    return f"""You are an AI assistant that MUST respond with ONLY valid JSON. No text before or after, just JSON.

Available tools:
{tools_desc}

When you need to use a tool, respond with this EXACT format:
{{
    "thought": "I need to calculate 2+2",
    "action": "calculator",
    "action_input": {{"expression": "2+2"}}
}}

When you have the final answer, respond with:
{{
    "thought": "I have the answer",
    "action": "Final Answer",
    "action_input": "The answer is 4"
}}

CRITICAL: Your response must be ONLY valid JSON. Start with {{ and end with }}. No markdown, no code blocks, no explanations."""


async def call_ollama(prompt: str, stream: bool = False) -> AsyncGenerator[str, None]:
    """Call Ollama API with CPU optimization"""
    async with httpx.AsyncClient(timeout=300.0) as client:
        payload = {
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": stream,
            "format": "json",  # Force JSON output
            "options": {
                "num_thread": OLLAMA_NUM_THREAD,
                "num_keep": OLLAMA_NUM_KEEP,
                "temperature": 0.3,  # Lower temperature for more consistent JSON
                "top_p": 0.9,
            }
        }
        
        async with client.stream(
            "POST",
            f"{OLLAMA_BASE_URL}/api/generate",
            json=payload
        ) as response:
            if response.status_code != 200:
                error_text = await response.aread()
                raise HTTPException(status_code=response.status_code, detail=error_text.decode())
            
            async for line in response.aiter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        if "response" in data:
                            yield data["response"]
                        if data.get("done", False):
                            break
                    except json.JSONDecodeError:
                        continue


async def call_ollama_sync(prompt: str) -> str:
    """Call Ollama API synchronously (for non-streaming)"""
    response_text = ""
    async for chunk in call_ollama(prompt, stream=False):
        response_text += chunk
    return response_text


def parse_agent_response(response: str) -> Optional[Dict]:
    """Parse agent response to extract JSON action - more robust parsing"""
    # Clean the response
    response = response.strip()
    
    # Try to find JSON block in code fences
    json_block = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
    if json_block:
        try:
            return json.loads(json_block.group(1))
        except json.JSONDecodeError:
            pass
    
    # Try to find JSON object with balanced braces (more robust)
    lines = response.split('\n')
    json_candidates = []
    current_json = ""
    brace_count = 0
    in_json = False
    
    for line in lines:
        for char in line:
            if char == '{':
                if not in_json:
                    in_json = True
                    current_json = ""
                current_json += char
                brace_count += 1
            elif char == '}':
                current_json += char
                brace_count -= 1
                if brace_count == 0 and in_json:
                    json_candidates.append(current_json)
                    current_json = ""
                    in_json = False
            elif in_json:
                current_json += char
    
    # Try each candidate
    for candidate in json_candidates:
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, dict) and "action" in parsed:
                return parsed
        except json.JSONDecodeError:
            continue
    
    # Try parsing entire response as JSON
    try:
        parsed = json.loads(response)
        if isinstance(parsed, dict) and "action" in parsed:
            return parsed
    except json.JSONDecodeError:
        pass
    
    # Last resort: try to extract just the action fields manually
    action_match = re.search(r'"action"\s*:\s*"([^"]+)"', response)
    if action_match:
        action = action_match.group(1)
        # Try to build a minimal JSON object
        result = {"action": action}
        
        # Try to get action_input
        if '"action_input"' in response:
            input_match = re.search(r'"action_input"\s*:\s*({[^}]+}|"[^"]+")', response)
            if input_match:
                try:
                    result["action_input"] = json.loads(input_match.group(1))
                except:
                    # Try to extract as string
                    str_match = re.search(r'"action_input"\s*:\s*"([^"]+)"', response)
                    if str_match:
                        result["action_input"] = str_match.group(1)
        
        # Try to get thought
        thought_match = re.search(r'"thought"\s*:\s*"([^"]+)"', response)
        if thought_match:
            result["thought"] = thought_match.group(1)
        
        return result if result.get("action") else None
    
    return None




@app.get("/health")
async def health():
    """Health check endpoint"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            ollama_status = response.status_code == 200
    except:
        ollama_status = False
    
    return {
        "status": "healthy" if ollama_status else "degraded",
        "ollama_connected": ollama_status,
        "model": MODEL_NAME
    }


@app.post("/chat")
async def chat(message: ChatMessage):
    """Simple chat endpoint without agentic capabilities"""
    if message.stream:
        async def generate():
            async for chunk in call_ollama(message.message, stream=True):
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"
            yield "data: [DONE]\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream"
        )
    else:
        response = await call_ollama_sync(message.message)
        return {"response": response}


@app.get("/agent")
async def agent_get():
    """Get usage instructions for the agent endpoint"""
    return {
        "message": "Use POST method to access the agent endpoint",
        "example": {
            "method": "POST",
            "url": "http://localhost:8000/agent",
            "headers": {"Content-Type": "application/json"},
            "body": {
                "message": "Calculate 10 * 5 and get weather for London",
                "stream": False,
                "max_iterations": 10
            }
        },
        "test_with_curl": 'curl -X POST http://localhost:8000/agent -H "Content-Type: application/json" -d "{\\"message\\": \\"Calculate 10 * 5\\"}"'
    }


@app.post("/agent")
async def agent(message: AgentMessage):
    """Agentic endpoint with ReAct-style tool calling"""
    
    conversation_history = []
    system_prompt = create_tool_schema_prompt()
    
    initial_prompt = f"""{system_prompt}

User question: {message.message}

Think step by step. If you need information, use a tool. When you have the answer, use action "Final Answer". Respond with JSON only."""
    
    if message.stream:
        async def generate_agent_response():
            iteration = 0
            current_prompt = initial_prompt
            
            while iteration < message.max_iterations:
                iteration += 1
                yield f"data: {json.dumps({'type': 'iteration', 'iteration': iteration})}\n\n"
                
                # Get LLM response
                response_text = ""
                async for chunk in call_ollama(current_prompt, stream=True):
                    response_text += chunk
                    yield f"data: {json.dumps({'type': 'thinking', 'chunk': chunk})}\n\n"
                
                # Parse response
                parsed = parse_agent_response(response_text)
                
                if not parsed:
                    yield f"data: {json.dumps({'type': 'error', 'message': 'Failed to parse response'})}\n\n"
                    break
                
                action = parsed.get("action", "")
                action_input = parsed.get("action_input", {})
                thought = parsed.get("thought", "")
                
                yield f"data: {json.dumps({'type': 'thought', 'content': thought})}\n\n"
                
                # Normalize action name (case-insensitive)
                action_lower = action.lower().strip()
                if action_lower == "final answer" or action_lower == "finalanswer":
                    # Handle both string and dict action_input
                    final_answer = action_input
                    if isinstance(action_input, dict):
                        final_answer = action_input.get("answer", action_input.get("response", str(action_input)))
                    elif not isinstance(action_input, str):
                        final_answer = str(action_input)
                    
                    yield f"data: {json.dumps({'type': 'final_answer', 'content': final_answer})}\n\n"
                    break
                
                # Execute tool
                if isinstance(action_input, str):
                    try:
                        action_input = json.loads(action_input)
                    except:
                        action_input = {"input": action_input}
                
                yield f"data: {json.dumps({'type': 'tool_call', 'tool': action, 'input': action_input})}\n\n"
                
                tool_result = execute_tool(action, action_input)
                
                yield f"data: {json.dumps({'type': 'tool_result', 'tool': action, 'result': tool_result})}\n\n"
                
                # Update conversation history
                conversation_history.append({
                    "thought": thought,
                    "action": action,
                    "action_input": action_input,
                    "tool_result": tool_result
                })
                
                # Build next prompt
                history_text = "\n".join([
                    f"Thought: {h['thought']}\nAction: {h['action']}\nResult: {json.dumps(h['tool_result'])}"
                    for h in conversation_history[-3:]  # Keep last 3 iterations
                ])
                
                current_prompt = f"""{system_prompt}

Previous steps:
{history_text}

User question: {message.message}

You have the information needed. Provide your final answer now. Respond with JSON only:
{{
    "thought": "I have completed the task",
    "action": "Final Answer",
    "action_input": "Your final answer here"
}}"""
            
            if iteration >= message.max_iterations:
                yield f"data: {json.dumps({'type': 'error', 'message': 'Max iterations reached'})}\n\n"
            
            yield "data: [DONE]\n\n"
        
        return StreamingResponse(
            generate_agent_response(),
            media_type="text/event-stream"
        )
    else:
        # Non-streaming agent response
        iteration = 0
        current_prompt = initial_prompt
        conversation_history = []
        
        while iteration < message.max_iterations:
            iteration += 1
            
            # Get LLM response
            response_text = await call_ollama_sync(current_prompt)
            
            # Parse response
            parsed = parse_agent_response(response_text)
            
            if not parsed:
                # Log the actual response for debugging
                print(f"Failed to parse response. Raw response: {response_text[:500]}")
                raise HTTPException(
                    status_code=500, 
                    detail=f"Failed to parse agent response. LLM returned: {response_text[:200]}..."
                )
            
            action = parsed.get("action", "")
            action_input = parsed.get("action_input", {})
            thought = parsed.get("thought", "")
            
            if action == "Final Answer" or action.lower() == "final answer":
                # Handle both string and dict action_input
                final_answer = action_input
                if isinstance(action_input, dict):
                    # If it's a dict, try to extract the answer
                    final_answer = action_input.get("answer", action_input.get("response", str(action_input)))
                elif not isinstance(action_input, str):
                    final_answer = str(action_input)
                
                return {
                    "response": final_answer,
                    "iterations": iteration,
                    "conversation_history": conversation_history
                }
            
            # Execute tool
            if isinstance(action_input, str):
                try:
                    action_input = json.loads(action_input)
                except:
                    action_input = {"input": action_input}
            
            tool_result = execute_tool(action, action_input)
            
            # Update conversation history
            conversation_history.append({
                "thought": thought,
                "action": action,
                "action_input": action_input,
                "tool_result": tool_result
            })
            
            # Auto-finalize for simple calculator queries after first tool execution
            if action == "calculator" and iteration == 1 and "result" in tool_result:
                result = tool_result.get("result")
                if result is not None:
                    return {
                        "response": f"The calculation result is {result}",
                        "iterations": iteration,
                        "conversation_history": conversation_history
                    }
            
            # Build next prompt - be more explicit about finalizing
            history_text = "\n".join([
                f"Thought: {h['thought']}\nAction: {h['action']}\nResult: {json.dumps(h['tool_result'])}"
                for h in conversation_history[-3:]
            ])
            
            # After getting tool results, strongly prompt for final answer
            if iteration >= 1:
                current_prompt = f"""{system_prompt}

Previous steps:
{history_text}

User question: {message.message}

You now have the information from the tool. Provide your FINAL ANSWER immediately. Use this format:
{{
    "thought": "I have the answer from the tool result",
    "action": "Final Answer",
    "action_input": "The answer is [your answer here]"
}}"""
            else:
                current_prompt = f"""{system_prompt}

Previous steps:
{history_text}

User question: {message.message}

Continue reasoning. Respond with JSON only."""
        
        raise HTTPException(status_code=500, detail="Max iterations reached without final answer")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


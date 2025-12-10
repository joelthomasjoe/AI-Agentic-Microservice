"""
Simple test script for the Agentic Microservice API
"""

import requests
import json
import sys

BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint"""
    print("Testing /health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False


def test_chat():
    """Test simple chat endpoint"""
    print("\nTesting /chat endpoint...")
    try:
        response = requests.post(
            f"{BASE_URL}/chat",
            json={"message": "What is 2+2?", "stream": False}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False


def test_agent():
    """Test agentic endpoint"""
    print("\nTesting /agent endpoint...")
    try:
        response = requests.post(
            f"{BASE_URL}/agent",
            json={
                "message": "Calculate 15 * 8 and get the weather for London",
                "stream": False,
                "max_iterations": 10
            }
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False


def test_agent_streaming():
    """Test agentic endpoint with streaming"""
    print("\nTesting /agent endpoint with streaming...")
    try:
        response = requests.post(
            f"{BASE_URL}/agent",
            json={
                "message": "What is 10 + 5?",
                "stream": True,
                "max_iterations": 5
            },
            stream=True
        )
        print(f"Status: {response.status_code}")
        print("Streaming response:")
        for line in response.iter_lines():
            if line:
                decoded = line.decode('utf-8')
                if decoded.startswith('data: '):
                    data = decoded[6:]
                    if data == '[DONE]':
                        break
                    try:
                        parsed = json.loads(data)
                        print(f"  {json.dumps(parsed, indent=2)}")
                    except:
                        print(f"  {data}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("Agentic Microservice API Test Suite")
    print("=" * 50)
    
    results = []
    results.append(("Health Check", test_health()))
    results.append(("Chat Endpoint", test_chat()))
    results.append(("Agent Endpoint", test_agent()))
    results.append(("Agent Streaming", test_agent_streaming()))
    
    print("\n" + "=" * 50)
    print("Test Results:")
    print("=" * 50)
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{name}: {status}")
    
    all_passed = all(result for _, result in results)
    sys.exit(0 if all_passed else 1)



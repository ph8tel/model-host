#!/usr/bin/env python3
"""
Simple testing client for vLLM OpenAI-compatible API.
Tests both Qwen 7B and Llama 8B inference servers.
"""

import requests
import json
import sys

def test_completion(model_name: str, port: int, prompt: str = "What is machine learning?") -> bool:
    """Test a single model endpoint"""
    url = f"http://localhost:{port}/v1/completions"
    
    payload = {
        "model": model_name,
        "prompt": prompt,
        "max_tokens": 100,
        "temperature": 0.7,
    }
    
    try:
        print(f"\n{'='*60}")
        print(f"Testing {model_name} on port {port}")
        print(f"{'='*60}")
        print(f"Prompt: {prompt}")
        print(f"{'-'*60}")
        
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        completion_text = result['choices'][0]['text'].strip()
        
        print(f"Response:\n{completion_text}")
        print(f"\nTokens used: {result.get('usage', {}).get('completion_tokens', 'N/A')}")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print(f"❌ Connection failed - is the server running on port {port}?")
        return False
    except requests.exceptions.Timeout:
        print(f"❌ Request timed out - server may be overloaded")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "="*60)
    print("vLLM OpenAI API Compatibility Test")
    print("="*60)
    
    # Test both servers
    results = []
    results.append(test_completion("Qwen/Qwen-7B-Instruct", 8000))
    results.append(test_completion("meta-llama/Llama-2-8B-Instruct", 8001))
    
    # Summary
    print(f"\n{'='*60}")
    print("Summary")
    print(f"{'='*60}")
    print(f"Qwen 7B (port 8000): {'✓ PASS' if results[0] else '✗ FAIL'}")
    print(f"Llama 8B (port 8001): {'✓ PASS' if results[1] else '✗ FAIL'}")
    
    sys.exit(0 if all(results) else 1)

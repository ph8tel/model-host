#!/usr/bin/env python3
"""
Llama 8B Instruct Server with vLLM OpenAI-compatible API wrapper.
Optimized for AMD GPU (RX 7900) without flash_attn.
"""

import os
from vllm.entrypoints.openai.api_server import run_server

if __name__ == "__main__":
    # vLLM OpenAI wrapper configuration
    os.environ.setdefault("VLLM_ATTENTION_BACKEND", "xformers")  # AMD GPU optimization
    
    # Run vLLM with OpenAI-compatible API
    run_server(
        host="0.0.0.0",
        port=8001,
        model="meta-llama/Llama-2-8B-Instruct",
        tensor_parallel_size=1,  # Single GPU
        gpu_memory_utilization=0.85,  # Conservative 85% for dual-model scenario
        dtype="float16",  # Use fp16 for efficiency
        disable_log_requests=False,
    )

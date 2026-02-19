#!/usr/bin/env python3
"""
Qwen 7B Instruct Server with vLLM OpenAI-compatible API wrapper.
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
        port=8000,
        model="Qwen/Qwen-7B-Instruct",
        tensor_parallel_size=1,  # Single GPU
        gpu_memory_utilization=0.9,  # 90% of 20GB VRAM
        dtype="float16",  # Use fp16 for efficiency
        disable_log_requests=False,
    )

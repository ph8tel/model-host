# Copilot Instructions for model-host

## Project Overview

**Purpose**: Host two LLM inference servers (Qwen 7B, Llama 8B) on a single machine with GPU acceleration, exposed securely via Cloudflare tunnel.

**Architecture**:
- Each model runs in its own Docker container with CUDA 12.1 runtime
- Models served via FastAPI with vLLM for optimized inference
- Cloudflare tunnel (`cloudflare/config.yml`) routes traffic: `qwen.yourdomain.com` → port 8000 (qwen7b), `llama.yourdomain.com` → port 8001 (llama8b)
- Intended deployment: docker-compose orchestration (not yet implemented)

## Project State

**Current Implementation**:
- `qwen-7b/`: Complete (qwenllm/qwen:cu114 base, FastAPI + vLLM server)
- `llama8b/`: Complete mirror structure
- `docker-compose.yml`: Fully orchestrated with GPU passthrough and Cloudflare tunnel service
- `cloudflare/config.yml`: Template (requires tunnel credentials)

**Remaining TODOs**:
1. Set Cloudflare tunnel token in environment (`CLOUDFLARE_TUNNEL_TOKEN`)
2. Build testing client for OpenAI API compatibility
3. Performance tuning for dual-model on single 20GB GPU

## Key Development Patterns

### Hardware & GPU Configuration
- **GPU**: AMD RX 7900 (20GB VRAM) - no flash_attn support
- **Base Image**: `qwenllm/qwen:cu114` (no flash_attn, xformers compatible)
- **Attention Backend**: `VLLM_ATTENTION_BACKEND=xformers` (required for AMD)
- **Memory Allocation**:
  - Qwen 7B: 90% utilization (18GB)
  - Llama 8B: 85% utilization (17GB) - conservative for dual-model scenario
  - Both run on same GPU via port isolation, not parallel inference

### Docker Setup
- **Base**: `qwenllm/qwen:cu114` with vLLM pre-installed
- **Pattern**: Isolated `Dockerfile` per model in `{model-name}/` directory
- **Port allocation**: Qwen on 8000, Llama on 8001
- **GPU passthrough**: `docker-compose.yml` uses `amdgpu` driver with compute/graphics capabilities

### vLLM + OpenAI Wrapper Architecture
- **API Pattern**: Uses vLLM's `openai.api_server.run_server()` for drop-in OpenAI compatibility
- **Key Parameters**:
  - `tensor_parallel_size=1` (single GPU, no distributed inference)
  - `dtype="float16"` for memory efficiency on 20GB VRAM
  - `gpu_memory_utilization`: Leave headroom for KV cache and batch processing
- **Server Script**: Minimal wrapper (`server.py`) that calls vLLM's built-in OpenAI wrapper
- **Models**: Qwen/Qwen-7B-Instruct and meta-llama/Llama-2-8B-Instruct (auto-download on first run)

### Docker Compose Orchestration
- **Service names** in compose (`qwen7b`, `llama8b`) mirror Cloudflare ingress service hostnames
- **Network**: Isolated `model-network` bridge for inter-service and tunnel communication
- **Cloudflare tunnel**: Runs as service, requires `CLOUDFLARE_TUNNEL_TOKEN` environment variable
- **Restart policy**: `unless-stopped` for resilience

## Development Workflows

### Local Testing Without Containers
1. Install dependencies: `pip install vllm fastapi uvicorn pydantic`
2. Set attention backend: `set VLLM_ATTENTION_BACKEND=xformers` (PowerShell on Windows)
3. Run single server: `python qwen-7b/server.py` or `python llama8b/server.py`
4. Test endpoint: `curl -X POST http://localhost:8000/v1/completions -H "Content-Type: application/json" -d '{"model":"Qwen/Qwen-7B-Instruct","prompt":"Hello"}'`

### Building & Running with Docker Compose
1. Ensure Docker has AMD GPU support: `docker run --device /dev/kfd --device /dev/dri rocm/rocm-terminal rocm-smi`
2. Build images: `docker-compose build`
3. Run services: `CLOUDFLARE_TUNNEL_TOKEN=<token> docker-compose up`
4. Verify health: `curl http://localhost:8000/health` (if health endpoint exists in vLLM)

### Model Download & Initialization
- Models (Qwen-7B-Instruct, Llama-2-8B-Instruct) auto-download from HuggingFace on first inference
- Set `HF_HOME` environment variable if using custom model cache location
- Initial startup may take 2-3 minutes for model loading

### Debugging
- Container logs: `docker-compose logs qwen7b` or `docker-compose logs llama8b`
- GPU status: `docker exec qwen7b-inference rocm-smi` (or use AMD equivalent)
- Check RAM/VRAM: Monitor during inference; if OOM, reduce `gpu_memory_utilization` in `server.py`
- Tunnel status: `docker-compose logs cloudflared`

## Important Conventions

1. **Port mapping** is fixed and must match `cloudflare/config.yml` ingress rules
2. **Service naming** in docker-compose must match hostnames in Cloudflare config (case-sensitive)
3. **Model paths/credentials** should use environment variables (not hardcoded)
4. **Resource constraints**: Both models on one machine requires careful memory management (consider quantization or smaller batches)

## File Reference Guide

- [README.md](../../README.md) — Project goals and outstanding tasks
- [qwen-7b/Dockerfile](../../qwen-7b/Dockerfile) — qwenllm/qwen base with vLLM setup
- [qwen-7b/server.py](../../qwen-7b/server.py) — Qwen 7B inference server with OpenAI API
- [llama8b/Dockerfile](../../llama8b/Dockerfile) — Mirror structure for Llama 8B
- [llama8b/server.py](../../llama8b/server.py) — Llama 8B inference server with OpenAI API
- [docker-compose.yml](../../docker-compose.yml) — Orchestrates both services with GPU passthrough and Cloudflare tunnel
- [cloudflare/config.yml](../../cloudflare/config.yml) — Tunnel routing rules and service references

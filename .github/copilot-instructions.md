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
- `qwen-7b/`: Partially started (Dockerfile skeleton, empty `server.py`)
- `llama8b/`: Not yet started (empty directory)
- `cloudflare/config.yml`: Complete tunnel configuration template

**Critical TODOs** (from README):
1. Complete Dockerfiles using vLLM base image
2. Implement FastAPI servers with vLLM model loading in `server.py` files
3. Create `docker-compose.yml` for orchestrating both services
4. Build testing client

## Key Development Patterns

### Docker Setup
- **Base**: `nvidia/cuda:12.1.1-runtime-ubuntu22.04` (GPU support)
- **Pattern**: Each model gets isolated Dockerfile in its directory (`{model-name}/Dockerfile`)
- **Port allocation**: Qwen on 8000, Llama on 8001 (as per Cloudflare config)

### FastAPI Server Structure
- Expected location: `{model-name}/server.py`
- Must accept HTTP requests and return inference results
- Use vLLM's OpenAI-compatible API wrapper for drop-in compatibility
- Listen on `0.0.0.0` with assigned port (hardcode or via environment variable)

### Cloudflare Integration
- Config at `cloudflare/config.yml` uses service hostnames from docker-compose
- Service names must match ingress rules: `qwen7b` service → `qwen.yourdomain.com`, `llama8b` service → `llama.yourdomain.com`
- Requires tunnel credentials JSON (referenced in config but excluded from repo)

## Development Workflows

### Local Testing Without Containers
- For rapid iteration on `server.py`, install vLLM + dependencies locally
- Run servers directly: `python qwen-7b/server.py` (ensure ports 8000, 8001 are free)

### Building and Running Containers
- Build individual models: `docker build -t qwen7b:latest qwen-7b/`
- Expected: Use `docker-compose up` once `docker-compose.yml` is created
- GPU passthrough: Ensure Docker daemon has `--gpus all` capability

### Debugging
- Check Cloudflare tunnel status: `cloudflared tunnel run <tunnel-id>`
- Verify services are responding: `curl http://localhost:8000/health` (if health endpoint exists)
- Inspect model loading in container: Review vLLM's initialization logs

## Important Conventions

1. **Port mapping** is fixed and must match `cloudflare/config.yml` ingress rules
2. **Service naming** in docker-compose must match hostnames in Cloudflare config (case-sensitive)
3. **Model paths/credentials** should use environment variables (not hardcoded)
4. **Resource constraints**: Both models on one machine requires careful memory management (consider quantization or smaller batches)

## File Reference Guide

- [README.md](../../README.md) — Project goals and outstanding tasks
- [qwen-7b/Dockerfile](../../qwen-7b/Dockerfile) — GPU runtime base (incomplete)
- [qwen-7b/server.py](../../qwen-7b/server.py) — FastAPI server (to implement)
- [llama8b/](../../llama8b/) — Mirror structure planned for llama8b
- [cloudflare/config.yml](../../cloudflare/config.yml) — Tunnel routing rules and service references

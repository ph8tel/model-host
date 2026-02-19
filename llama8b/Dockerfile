# LLAMA 8B INFERENCE CONTAINER
# AMD GPU optimized - no flash_attn required
FROM qwenllm/qwen:cu114

RUN pip install --no-cache-dir \
    fastapi==0.104.1 \
    vllm==0.2.7 \
    pydantic==2.5.0 \
    uvicorn==0.24.0

WORKDIR /app
COPY server.py /app/server.py

EXPOSE 8001

CMD ["python", "server.py"]

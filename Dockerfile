# Lean non-root MCP container for Render Box (zero secrets; answers initialize and tools/list out of the box).
# For the full Ubuntu + FFmpeg + Chromium + ML tools image, build render/images/Dockerfile instead.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    RENDER_DATA=/data \
    RENDER_BIND=0.0.0.0 \
    RENDER_PORT=8080 \
    RENDER_KNOWLEDGE_MCP_URL=https://superdirector.app/mcp/knowledge

WORKDIR /app

COPY pyproject.toml README.md LICENSE ./
COPY render ./render
COPY skills ./skills
COPY docs ./docs
COPY examples ./examples

RUN pip install --no-cache-dir . \
    && useradd -m -u 1000 -s /bin/sh render \
    && mkdir -p /data \
    && chown -R render:render /app /data \
    && chmod 0711 /data

USER render
VOLUME ["/data"]
EXPOSE 8080

CMD ["python3", "-m", "render.serve"]

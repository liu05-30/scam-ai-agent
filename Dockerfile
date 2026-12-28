FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONUTF8=1
RUN pip install --no-cache-dir uv==0.13.15
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
COPY app ./app
COPY mcp_server ./mcp_server
COPY data ./data
RUN mkdir -p runtime && chmod 777 runtime
EXPOSE 8000
CMD ["uv","run","--no-sync","python","-m","app.web"]

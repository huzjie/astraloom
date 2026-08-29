# astraloom —— 长时程多智能体协作平台
FROM python:3.11-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# 仅安装运行所需的可选依赖（内核为纯标准库，零强依赖）
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt || true

COPY . .

RUN mkdir -p data/logs data/queue data/checkpoints

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/healthz')" || exit 1

ENTRYPOINT ["python", "-m", "astraloom"]
CMD ["serve", "--host", "0.0.0.0", "--port", "8000"]

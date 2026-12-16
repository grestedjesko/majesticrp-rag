FROM node:22-alpine AS web
WORKDIR /web
COPY web/package*.json ./
RUN npm ci --no-fund --no-audit
COPY web/ ./
RUN npm run build

FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HF_HOME=/cache HF_HUB_DOWNLOAD_TIMEOUT=120 OMP_NUM_THREADS=4
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY backend/requirements*.txt ./
RUN if [ "$(uname -m)" = "x86_64" ]; then pip install --no-cache-dir torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu; else pip install --no-cache-dir torch==2.6.0; fi
RUN pip install --no-cache-dir --timeout 120 -r requirements-full.txt
COPY backend/ backend/
COPY data/final_chunks.json data/frida_embeddings.npy data/
COPY --from=web /web/dist web/dist
EXPOSE 8000
CMD ["sh","-c","python -m backend.download_models && export HF_HUB_OFFLINE=1 && exec python -m uvicorn backend.app:app --host 0.0.0.0 --port 8000"]

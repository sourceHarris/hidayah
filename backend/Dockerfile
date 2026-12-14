# Hidayah API — production image.
# Build:  docker build -t hidayah-api backend
# Run:    docker run -p 8000:8000 --env-file backend/.env hidayah-api
# Serve it behind HTTPS (most hosts — Render, Railway, Fly.io, Cloud Run — do this for you).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

# CPU-only PyTorch keeps the image far smaller than the default CUDA build.
COPY requirements.txt .
RUN pip install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt

COPY . .
RUN useradd --create-home hidayah && chown -R hidayah /app
USER hidayah

EXPOSE 8000
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]

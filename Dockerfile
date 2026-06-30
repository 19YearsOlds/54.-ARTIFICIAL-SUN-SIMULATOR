FROM nvidia/cuda:12.1-devel-ubuntu22.04

ENV PYTHONUNBUDDEFERED=1 \
    PYTHONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=off \
    POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_NO_INTERACTION=1

WORKDIR /app

RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    python3-venv \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
EXPOSE 8000 3000
CMD ["sh", "-c", "uvcorn src.api.main:app --host 0.0.0.0 --port 8000 & cd frontend && npm run dev"]

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    APP_ENV=production \
    PORT=8000

WORKDIR /app

# Install Python dependencies first for better Docker layer caching
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --upgrade pip && pip install -r backend/requirements.txt

# Copy project source, datasets, and frontend
COPY backend/ backend/
COPY frontend/ frontend/
COPY data/ data/

# Train the ML model during image build so container starts instantly with real artifacts
RUN python backend/scripts/train_model.py

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port ${PORT:-8000}"]

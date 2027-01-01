FROM python:3.12-slim

WORKDIR /app

COPY docker/requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY tests/ ./tests/
COPY audit.sql .
COPY run_pipeline.py .

RUN mkdir -p data/raw data/processed data/curated reports logs

CMD ["python", "run_pipeline.py"]

FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MODEL_PATH=/app/models \
    DATA_PATH=/app/data \
    OUTPUT_PATH=/app/data/output \
    SAMPLES_PATH=/app/samples \
    ALLOW_EXTERNAL_AI=false

COPY requirements.txt ./
COPY app ./app
COPY frontend ./frontend
COPY samples ./samples

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000 8501

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

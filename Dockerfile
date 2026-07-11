FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY bot/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY bot/ ./bot/

WORKDIR /app/bot

RUN mkdir -p /app/data

VOLUME ["/app/data"]

CMD ["python", "main.py"]

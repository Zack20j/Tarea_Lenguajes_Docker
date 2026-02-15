# Dockerfile real de ejemplo para analizar con lexer
FROM python:3.11-slim

LABEL maintainer="marlon@example.com"

WORKDIR /app

COPY . /app

ARG PORT=8000
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

CMD ["python", "app.py"]

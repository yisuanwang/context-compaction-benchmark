FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY case/transcript/ /app/transcript/
COPY case/workspace/ /app/workspace/

RUN mkdir -p /app/output

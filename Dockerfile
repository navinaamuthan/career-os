# syntax=docker/dockerfile:1
FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md ./
COPY engine ./engine
COPY config ./config
COPY database ./database
COPY profile ./profile
COPY prompts ./prompts
COPY templates ./templates
COPY scripts ./scripts

RUN pip install --no-cache-dir -e .

ENV CAREER_OS_ENV=production
CMD ["career-os", "doctor"]

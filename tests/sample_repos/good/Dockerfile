FROM python:3.12-slim AS builder
WORKDIR /app
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc && \
    rm -rf /var/lib/apt/lists/*
COPY . .

FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /app /app
CMD ["python", "app.py"]
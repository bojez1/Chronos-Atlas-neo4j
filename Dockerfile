# --- STAGE 1: Builder (Optimized for Dependency Installation) ---
FROM python:3.11-alpine AS builder

# Environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install build dependencies (git, build-base for C-extensions)
RUN apk update \
    && apk add --no-cache git build-base \
    && pip install --upgrade pip \
    && rm -rf /var/cache/apk/*

COPY requirements.txt .

# Install dependencies and create wheels.
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /usr/src/app/wheels -r requirements.txt \
    && apk del git build-base \
    && rm -rf /var/cache/apk/*

# --- STAGE 2: Final (Minimal Runtime Image) ---
FROM python:3.11-alpine AS final

# Environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Copy pre-built wheels from the builder stage
COPY --from=builder /usr/src/app/wheels /wheels

# Add minimal required runtime dependencies and install wheels
RUN apk update \
    && apk add --no-cache libstdc++ openssl \
    && pip install --no-cache-dir /wheels/* \
    && rm -rf /wheels \
    && rm -rf /var/cache/apk/*

# Copy application code and entrypoint
COPY . /app
COPY scripts/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

EXPOSE 8080

# FIX: Use shell form for ENTRYPOINT to reliably execute the script.
ENTRYPOINT ["/bin/sh", "/usr/local/bin/entrypoint.sh"]
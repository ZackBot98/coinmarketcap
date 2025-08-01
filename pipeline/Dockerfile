# Use official Python slim image as base
FROM python:3.9-slim as builder

# Set working directory
WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    python3-dev \
    tzdata \
    && rm -rf /var/lib/apt/lists/*

# Set the timezone
ENV TZ=America/New_York

# Copy requirements first to leverage Docker cache
COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# Final stage
FROM python:3.9-slim

# Install tzdata and set timezone
RUN apt-get update && apt-get install -y --no-install-recommends \
    tzdata \
    && rm -rf /var/lib/apt/lists/*

ENV TZ=America/New_York
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# Create non-root user with actual UID/GID
RUN groupadd -g 1002 pipeline-group && \
    useradd -u 1001 -g pipeline-group -s /sbin/nologin container-user

# Set working directory
WORKDIR /app

# Copy wheels from builder
COPY --from=builder /app/wheels /wheels

# Install Python packages
RUN pip install --no-cache /wheels/*

# Copy application code
COPY src/app /app

# Set ownership
RUN chown -R container-user:pipeline-group /app

# Switch to non-root user
USER container-user

# Run the application
CMD ["python", "master.py"]
 
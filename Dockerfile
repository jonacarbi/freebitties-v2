FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    ca-certificates \
    procps \
    xvfb \
    && rm -rf /var/lib/apt/lists/*

# Install Playwright browsers
RUN pip install playwright==1.40.0
RUN playwright install chromium
RUN playwright install-deps

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/
COPY config/ ./config/
COPY .env.example .env

# Create necessary directories
RUN mkdir -p logs browser_data

# Set environment variables
ENV PYTHONPATH=/app/src
ENV BROWSER_HEADLESS=true
ENV DEBUG_MODE=false

# Expose health check port
EXPOSE 8000

# Run the bot
CMD ["python", "src/main.py"]
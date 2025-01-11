# Use Python 3.12 slim image
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        curl \
        libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file
COPY backend/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY backend/src ./src
COPY backend/tests ./tests

# Run tests
RUN python -m pytest

# Expose port
EXPOSE 8000

# Start the application
CMD ["uvicorn", "src.eeg_learning.api.main:app", "--host", "0.0.0.0", "--port", "8000"] 
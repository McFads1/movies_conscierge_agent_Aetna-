# Use official Python runtime as base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY src/ ./src/
COPY db/ ./db/
COPY .env .env

# Set Python path
ENV PYTHONPATH=/app

# Run the CLI by default
CMD ["python", "src/main.py"]

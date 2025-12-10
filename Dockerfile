FROM python:3.11-slim

# Install curl for health checks
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code and startup script
COPY app.py .
COPY start.sh .
RUN chmod +x start.sh

# Expose ports
EXPOSE 8000

# Start with script that pulls model first
CMD ["./start.sh"]


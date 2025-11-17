FROM python:3.10-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy test code
COPY tests/ ./tests/
COPY agents/ ./agents/
COPY .env* ./

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Create logs directory
RUN mkdir -p logs reports

# Run the tests
CMD ["python", "tests/run_docker_tests.py"]

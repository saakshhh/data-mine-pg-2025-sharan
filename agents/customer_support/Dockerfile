FROM python:3.10-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy agent code
COPY agents/customer_support/ ./agents/customer_support/
COPY .env* ./

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Expose port for API (if needed)
EXPOSE 8000

# Run the agent
CMD ["python", "agents/customer_support/agent.py"]

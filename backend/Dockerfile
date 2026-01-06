FROM python:3.11-slim

WORKDIR /app

# Install system dependencies if needed
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY pyproject.toml .
# Create a dummy README to satisfy build systems if needed, or just install direct deps
# Since we are using pyproject.toml, let's just install via pip directly for now to be simple
# or utilize the file. For simplicity, we'll install based on the file.
RUN pip install --no-cache-dir .

# Copy application code
COPY . .

# Command to run the application (Production)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

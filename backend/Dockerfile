# Use a lightweight Python image
FROM python:3.12-slim

WORKDIR /app

# Prevent Python from generating .pyc files
ENV PYTHONDONTWRITEBYTECODE=1

# Display logs immediately
ENV PYTHONUNBUFFERED=1

# Install dependencies separately to take advantage of Docker caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application and database migrations
COPY app/ ./app/
COPY migrations/ ./migrations/
COPY alembic.ini .

# Run the application as a non-root user
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

# Start the FastAPI server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

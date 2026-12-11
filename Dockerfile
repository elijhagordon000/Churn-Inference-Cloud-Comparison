FROM python:3.11-slim
# Start from a lightweight Python 3.11 image

WORKDIR /app
# Make /app the current working directory
COPY requirements.txt .
# Copy requirements.txt into /app
RUN pip install --no-cache-dir -r requirements.txt
# Install Python dependencies


COPY inference ./inference
COPY models ./models
# Copy inference code and trained model into the image
EXPOSE 8000
# Document that the application listens on port 8000
CMD ["uvicorn", "inference.api:app", "--host", "0.0.0.0", "--port", "8000"]
# Actually start the FastAPI application



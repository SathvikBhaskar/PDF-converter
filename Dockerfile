FROM python:3.11-slim

# Install LibreOffice headless for DOCX/PPT → PDF conversion
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        libreoffice-writer \
        libreoffice-impress \
        libreoffice-common \
        fonts-dejavu \
        fonts-liberation \
        build-essential \
        python3-dev \
        libcairo2-dev \
        pkg-config \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for Docker layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app code
COPY . .

# Create temp directories
RUN mkdir -p /tmp/easypdf_uploads /tmp/easypdf_downloads

# Expose port
EXPOSE 8080

# Run with gunicorn (1 worker, 120s timeout for large file conversions, dynamic port for Render)
CMD gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 1 --timeout 180 app:app

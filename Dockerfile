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
COPY app.py database.py ./
COPY static/ ./static/
COPY templates/ ./templates/

# Create temp directories
RUN mkdir -p /tmp/easypdf_uploads /tmp/easypdf_downloads

# Expose port
EXPOSE 8080

# Preserve the optional platform port and forward signals to Gunicorn.
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 1 --timeout 180 app:app"]

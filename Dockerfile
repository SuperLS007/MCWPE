# Multi-stage build for MCWPE
FROM python:3.10-slim as builder

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Production stage
FROM python:3.10-slim

# Create non-root user
RUN useradd --create-home --shell /bin/bash mcwpe

# Set working directory
WORKDIR /app

# Copy Python packages from builder stage
COPY --from=builder /root/.local /home/mcwpe/.local

# Copy application code
COPY src/ ./src/
COPY run.py .
COPY manage_outputs.py .
COPY config.ini.template .
COPY *.md ./

# Create necessary directories
RUN mkdir -p data/cache output && \
    chown -R mcwpe:mcwpe /app

# Switch to non-root user
USER mcwpe

# Add local Python packages to PATH
ENV PATH=/home/mcwpe/.local/bin:$PATH

# Set Python path
ENV PYTHONPATH=/app/src:$PYTHONPATH

# Expose port (if needed for future web interface)
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import src.config; print('OK')" || exit 1

# Default command
CMD ["python", "run.py"]
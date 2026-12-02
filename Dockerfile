FROM python:3.12-slim

# Python execution settings
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8080

WORKDIR /app

# Create non-root user
RUN groupadd --system appuser \
    && useradd --system --create-home \
        --gid appuser appuser

# Install application dependencies
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY --chown=appuser:appuser app.py .
COPY --chown=appuser:appuser web/ ./web/
COPY --chown=appuser:appuser recommendation/ ./recommendation/
COPY --chown=appuser:appuser .streamlit/config.toml ./.streamlit/config.toml

# Run as non-root user
USER appuser

EXPOSE 8080

# Start Streamlit
CMD ["sh", "-c", "exec python -m streamlit run app.py --server.address=0.0.0.0 --server.port=${PORT:-8080} --server.headless=true"]

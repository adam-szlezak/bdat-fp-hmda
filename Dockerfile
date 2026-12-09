# Streamlit app image for the HMDA project.
# The app reads pre-computed CSV/JSON exports, so no database is needed inside the container.
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install only what the app needs (keeps the image small and builds fast).
COPY requirements-app.txt .
RUN pip install -r requirements-app.txt

# App code plus the exported results it reads.
COPY app/ app/
COPY data/processed/ data/processed/
COPY results/modeling_2025_final/ results/modeling_2025_final/

# Run as a non-root user.
RUN useradd --create-home appuser
USER appuser

EXPOSE 8501

# Docker marks the container unhealthy if Streamlit stops answering.
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"

CMD ["streamlit", "run", "app/mortgage_usa_app_updated.py", \
     "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]

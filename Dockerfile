FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 SENTRIFORGE_DB=/app/runtime/incidents.db
ARG ADVANCED=false
COPY requirements*.txt ./
RUN pip install --no-cache-dir -r requirements.txt && if [ "$ADVANCED" = "true" ]; then pip install --no-cache-dir -r requirements-advanced.txt; fi && useradd -m appuser && mkdir -p /app/runtime && chown appuser:appuser /app/runtime
COPY sentriforge sentriforge
COPY static static
COPY knowledge knowledge
USER appuser
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=3)"
EXPOSE 8000
CMD ["uvicorn","sentriforge.api:app","--host","0.0.0.0","--port","8000"]

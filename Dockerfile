FROM python:3.12-slim
WORKDIR /app
COPY server.py accounts.py management.py reader.py tutor.py .
COPY site/ site/
RUN test -s site/library-data/index.json || (echo "Missing Bible data: run python3 import_bible.py and python3 build_study.py before building." >&2; exit 1)
RUN useradd --system --uid 10001 bible && mkdir -p /app/data && chown 10001:10001 /app/data
USER 10001
EXPOSE 8080
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')"]
CMD ["python", "server.py"]

FROM python:3.12-slim
WORKDIR /app
COPY server.py accounts.py management.py reader.py tutor.py bible_dictionary.py word_explain.py .
COPY site/ site/
RUN test -s site/library-data/index.json || (echo "Missing Bible data: run python3 import_bible.py and python3 build_study.py before building." >&2; exit 1)
RUN python -c "from bible_dictionary import verify; verify('site/library-data', full=True)" || (echo "Missing or invalid dictionary: run python3 scripts/build_bible_dict.py before building." >&2; exit 1)
RUN python -c "import json; assert json.load(open('site/library-data/index.json'))['study']['recommendation_schema']==2" || (echo "Regenerate study data: run python3 build_study.py after the dictionary build." >&2; exit 1)
RUN useradd --system --uid 10001 bible && mkdir -p /app/data && chown 10001:10001 /app/data
USER 10001
EXPOSE 8080
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 BIBLE_REQUIRE_DICTIONARY=1
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')"]
CMD ["python", "server.py"]

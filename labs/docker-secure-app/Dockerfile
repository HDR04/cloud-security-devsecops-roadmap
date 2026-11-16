# Secure image — Week 2 target: < 150 MB, non-root, no secret in the image.
# Multi-stage: the builder stage shows the pattern (here there is nothing
# to compile — stdlib only — so it just hands app.py to the runtime stage).
FROM python:3.12-slim AS builder
WORKDIR /app
COPY app.py .

FROM python:3.12-slim AS runtime
RUN groupadd -r app && useradd -r -g app app
WORKDIR /app
COPY --from=builder /app/app.py .
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
CMD ["python", "app.py"]

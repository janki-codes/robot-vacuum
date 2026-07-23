FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml ./
COPY src/ ./src/

RUN pip install --no-cache-dir .

VOLUME /logs

ENTRYPOINT ["vacuum-service"]
CMD ["/logs/valid_session.jsonl"]

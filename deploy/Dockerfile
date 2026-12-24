FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get -y update && apt-get -y upgrade && apt-get -y install dumb-init curl git && apt-get clean

# Add a user to run the app
RUN useradd -m -U -d /app arduino

WORKDIR /app

COPY --chown=root:root pyproject.toml poetry.lock /app/

RUN python3 -m venv /app/venv && . /app/venv/bin/activate && \
    pip install --no-cache poetry==2.4.1 && \
    poetry config virtualenvs.create false && \
    poetry install --only main

COPY --chown=root:root *.py /app/
COPY --chown=root:root deps /app/deps
COPY --chown=root:root deploy/start.sh /app/start.sh

RUN chmod +x /app/start.sh

USER arduino

ENTRYPOINT ["/app/start.sh"]

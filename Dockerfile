FROM python:latest
LABEL authors="csmith20006140"

WORKDIR /src
COPY .. .

RUN rm -rf .venv
RUN rm -rf .idea
RUN rm -f Dockerfile

ENTRYPOINT ["python", "server.py", "8000"]
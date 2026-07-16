FROM python:3.11-slim

ARG USER_ID=1000
ARG GROUP_ID=1000

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential libpq-dev curl git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace

COPY requirements.txt /workspace/requirements.txt

RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r /workspace/requirements.txt

RUN groupadd -g ${GROUP_ID} vscode && \
    useradd -u ${USER_ID} -g vscode -m vscode
USER vscode

ENTRYPOINT ["/bin/bash"]

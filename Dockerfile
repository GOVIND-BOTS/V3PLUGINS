FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg git build-essential curl unzip ca-certificates openssl \
    fonts-noto-core chromium \
    && update-ca-certificates \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://deno.land/install.sh | sh
ENV PATH="/root/.deno/bin:$PATH"
RUN deno --version

COPY launcher.py /app/launcher.py
COPY hosted_agent.py /app/hosted_agent.py
COPY railway.json /app/railway.json

CMD ["python", "launcher.py"]

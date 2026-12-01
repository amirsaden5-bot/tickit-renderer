FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends fonts-noto-core libraqm0 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY render.py server.py ./
COPY assets ./assets
EXPOSE 8080
CMD ["python", "server.py"]

FROM python:3.10-slim

# Cấu hình biến môi trường Python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONIOENCODING=utf-8

WORKDIR /app

# Cài đặt Git (do update_wiki.py sử dụng Git để auto-commit)
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

# Copy source code và cấu hình
COPY pyproject.toml .
COPY src/ ./src/

# Cài đặt dependencies (bao gồm cả package hia-wiki-mcp)
RUN pip install --no-cache-dir -e .

# Thiết lập điểm khởi chạy mặc định (Giao tiếp qua stdio)
ENTRYPOINT ["hia-wiki-mcp"]

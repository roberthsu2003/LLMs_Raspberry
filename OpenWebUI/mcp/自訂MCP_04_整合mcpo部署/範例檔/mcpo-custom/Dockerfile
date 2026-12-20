FROM python:3.11-slim

WORKDIR /app

# 先安裝套件，日後只改程式時可以沿用快取
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py test_tools.py ./

EXPOSE 8000

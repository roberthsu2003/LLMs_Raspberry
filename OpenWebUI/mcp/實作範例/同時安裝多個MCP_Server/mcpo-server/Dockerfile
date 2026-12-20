FROM python:3.11-slim

WORKDIR /app

# "mcp<2" 限制版本，避免裝到 mcpo 尚未支援的新版
RUN pip install --no-cache-dir "mcp<2" mcpo mcp-server-time mcp_weather_server

COPY config.json .

EXPOSE 8000

CMD ["mcpo", "--port", "8000", "--config", "/app/config.json"]

FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY youfix_bot ./youfix_bot
# данные (prices/catalog/config/orders.json) монтируются в /app/data, база - в /app/state
ENV DATA_DIR=/app/data DB_PATH=/app/state/youfix.db HTTP_HOST=0.0.0.0 HTTP_PORT=8811
RUN useradd -m bot && mkdir -p /app/state && chown bot /app/state
USER bot
EXPOSE 8811
CMD ["python", "-m", "youfix_bot.main"]

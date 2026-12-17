FROM python:3.12-slim

WORKDIR /app

# Конфігурація зі змінних оточення. Файлу .env в образі немає, бо копіюється лише src/. PYTHONPATH потрібен, бо код лежить у src/app, а APP_HOST=0.0.0.0 робить сервіс доступним ззовні контейнера.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності окремим шаром, щоб зміна коду не перезбирала їх.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Процес працює від звичайного користувача app, а не від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Порт сервісу і команда запуску, така сама, як у make run.
EXPOSE 8000
CMD ["python", "-m", "app"]
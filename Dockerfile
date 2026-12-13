FROM python:3.12-slim

WORKDIR /app

# Python знаходить пакет app у src, а сервіс приймає запити ззовні контейнера.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Зміни в коді не скидають кеш шару із залежностями.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Сервіс працює від окремого користувача без прав адміністратора.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Оголошуємо стандартний порт і запускаємо той самий модуль, що й make run.
EXPOSE 8000
CMD ["python", "-m", "app"]

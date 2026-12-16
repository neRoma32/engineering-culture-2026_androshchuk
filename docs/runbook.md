# Runbook

## Як запустити

Виберіть один спосіб. Порт 8000 має бути вільним.

Локально з кореня репозиторію у WSL або Linux:

```bash
APP_ENV=local APP_HOST=127.0.0.1 APP_PORT=8000 make run
```

Або запустіть реліз у Docker:

```bash
docker run --rm --name helpdesk -p 127.0.0.1:8000:8000 -e APP_ENV=production ghcr.io/neroma32/engineering-culture-2026_androshchuk:v0.1.1
```

Залиште термінал відкритим. Дочекайтеся повідомлення `Application startup complete.`

## Як перевірити, що сервіс живий

У другому терміналі виконайте:

```bash
curl -fsS --max-time 3 http://127.0.0.1:8000/health
```

Очікувана відповідь для версії 0.1.1:

```json
{"status":"ok","version":"0.1.1"}
```

## Де логи

Локально дивіться вивід у терміналі з `make run`.
Для запущеного контейнера перегляньте останні 50 рядків у другому терміналі:

```bash
docker logs --tail 50 helpdesk
```

Якщо контейнер уже завершив роботу, дивіться вивід першого термінала.
Після запиту до `/health` шукайте `GET /health` і код `200`.

## Як відкотити реліз

Після зупинки сервісу заявки в пам'яті зникнуть. Зупиніть поточний запуск
клавішами Ctrl+C у першому терміналі та запустіть попередній реліз:

```bash
docker run --rm --name helpdesk -p 127.0.0.1:8000:8000 ghcr.io/neroma32/engineering-culture-2026_androshchuk:v0.1.0
```

Повторіть перевірку `/health`. Очікуйте `{"status":"ok","version":"0.1.0"}`.
[Детальна інструкція з відкату](rollback.md).

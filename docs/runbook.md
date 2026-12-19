# Runbook

## Як запустити

Локально, потрібен `.env` з `APP_ENV=local`:

```bash
make run
```

З релізного образу:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/bohdanhry/engineering-culture-2026-hrytsaiuk:v0.1.1
```

Без `APP_ENV` сервіс не стартує.

## Як перевірити, що сервіс живий

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь: `{"status":"ok","version":"0.1.1"}`. Якщо відповіді немає, дивіться логи нижче.

Стан у числах: кількість запитів, помилок `5xx`, розбивка за кодами і p95 тривалості. Лічильники в пам'яті, після перезапуску починаються з нуля.

```bash
curl http://127.0.0.1:8000/metrics
```

## Де логи

Сервіс пише в стандартний вивід по одному рядку JSON на кожен запит, з полями `ts`, `level`, `event`, `request_id`, `method`, `path`, `status`, `duration_ms`. Локально це вікно, де працює `make run`. У контейнері:

```bash
docker ps
docker logs <ідентифікатор контейнера> 2>&1 | grep '"level": "error"'
```

Знайти один запит за номером із заголовка `X-Request-ID`: `grep <request_id>` по тому самому виводу.

## Як відкотити реліз

Порядок і причини в [rollback.md](rollback.md). Відкат починається цією командою, потім перевірка `/health`, яка має показати версію `0.1.0`:

```bash
docker run --rm -p 8000:8000 ghcr.io/bohdanhry/engineering-culture-2026-hrytsaiuk:v0.1.0
curl http://127.0.0.1:8000/health
```

## Сервіс віддає 500

Побачити, що помилки є, і скільки:

```bash
curl -s http://127.0.0.1:8000/metrics
```

Поле `errors_total` більше нуля означає відповіді 5xx. Знайти першу помилку, її шлях і клас винятку в полі `error`:

```bash
grep -m1 '"status": 500' service.log
```

У контейнері той самий пошук іде через `docker logs <ідентифікатор контейнера> 2>&1 | grep -m1 '"status": 500'`. Зупинити шкоду першим кроком: відкотити останню зміну окремим pull request.

```bash
git log --oneline -5 main
git revert --no-edit <хеш коміту>
```

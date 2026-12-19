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

## Де логи

Сервіс пише в стандартний вивід, у файл нічого не потрапляє. Локально це вікно, де працює `make run`, там uvicorn друкує рядок на кожен запит. У контейнері:

```bash
docker ps
docker logs <ідентифікатор контейнера>
```

Часу в цих рядках немає, а повідомлення сервісу йдуть вперемішку з рядками uvicorn.

## Як відкотити реліз

Порядок і причини в [rollback.md](rollback.md). Відкат починається цією командою, потім перевірка `/health`, яка має показати версію `0.1.0`:

```bash
docker run --rm -p 8000:8000 ghcr.io/bohdanhry/engineering-culture-2026-hrytsaiuk:v0.1.0
curl http://127.0.0.1:8000/health
```
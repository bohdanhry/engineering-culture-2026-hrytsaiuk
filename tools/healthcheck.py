"""Перевірка готовності сервісу через ендпойнт /health."""

import sys
import urllib.error
import urllib.request

TIMEOUT_SECONDS = 5


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if not args:
        print(
            "Використання: python healthcheck.py <base_url>\n"
            "Приклад: python healthcheck.py http://127.0.0.1:8000",
            file=sys.stderr,
        )
        return 2

    base_url = args[0].rstrip("/")
    url = f"{base_url}/health"

    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
            status = response.getcode()
    except urllib.error.HTTPError as exc:
        print(f"healthcheck failed: HTTP {exc.code} для {url}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"healthcheck failed: {exc.reason} для {url}", file=sys.stderr)
        return 1
    except TimeoutError:
        print(f"healthcheck failed: таймаут ({TIMEOUT_SECONDS}s) для {url}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"healthcheck failed: {exc} для {url}", file=sys.stderr)
        return 1

    if status != 200:
        print(f"healthcheck failed: очікувався статус 200, отримано {status}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

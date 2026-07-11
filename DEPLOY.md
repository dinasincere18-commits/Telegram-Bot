# Деплой ClosetSwap на VPS

Бот работает через **long polling** — открытый HTTP-порт и nginx не нужны. Нужен только исходящий HTTPS к `api.telegram.org`.

## Автодеплой (GitHub Actions)

При пуше в `main` workflow `.github/workflows/deploy.yml` по SSH обновляет `/opt/closetswap` и делает `docker compose up -d --build`.

Нужные secrets в репозитории:

| Secret | Пример |
|--------|--------|
| `VPS_HOST` | `103.228.171.213` |
| `VPS_USER` | `root` |
| `VPS_PASSWORD` | пароль SSH |
| `TELEGRAM_BOT_TOKEN` | токен BotFather |
| `REPO_URL` | `https://github.com/dinasincere18-commits/Telegram-Bot.git` |

Ручной запуск: Actions → Deploy to VPS → Run workflow.

## 1. Подготовка

1. Создайте бота у [@BotFather](https://t.me/BotFather) и скопируйте токен.
2. На VPS: Ubuntu 22.04+ / Debian 12, Python 3.11+ или Docker.

```bash
cp .env.example .env
nano .env   # вставьте TELEGRAM_BOT_TOKEN
```

`.env` в git не коммитить.

---

## Вариант A — Docker (рекомендуется)

```bash
# на VPS
git clone <ваш-репозиторий> /opt/closetswap
cd /opt/closetswap
cp .env.example .env
nano .env

docker compose up -d --build
docker compose logs -f bot
```

Полезные команды:

```bash
docker compose restart bot
docker compose down
docker volume ls   # данные SQLite в volume bot-data
```

---

## Вариант B — systemd + venv

```bash
sudo useradd -r -s /usr/sbin/nologin closetswap
sudo mkdir -p /opt/closetswap
sudo git clone <ваш-репозиторий> /opt/closetswap
cd /opt/closetswap

sudo python3.11 -m venv .venv
sudo .venv/bin/pip install -r bot/requirements.txt

cp .env.example .env
nano .env

sudo mkdir -p bot/data
sudo chown -R closetswap:closetswap /opt/closetswap

sudo cp deploy/closetswap.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now closetswap
sudo systemctl status closetswap
```

Логи: `journalctl -u closetswap -f`

---

## Переменные окружения

| Переменная | Обязательно | Описание |
|------------|-------------|----------|
| `TELEGRAM_BOT_TOKEN` | да | Токен BotFather |
| `DATABASE_URL` | нет | По умолчанию SQLite в `data/wardrobe.db` |

---

## Бэкап

SQLite-файл — это вся база. При Docker:

```bash
docker compose exec bot ls -la /app/data
# или скопировать volume
```

При systemd: файл `bot/data/wardrobe.db` (или путь из `DATABASE_URL`).

# СанСтройКап — сайт строительной компании

![CI](https://github.com/GlebTrifonov/ssk-site/actions/workflows/ci.yml/badge.svg)

Сайт-визитка строительной компании из Гродно: услуги, выполненные объекты с фотогалереей, отзывы клиентов и форма заявки с уведомлением в Telegram.

**Тестовый сайт:** https://sskstaging.duckdns.org — данные и фото для примера, не настоящие. Пожалуйста, не оставляйте в форме реальные контакты.

## Возможности

- Услуги, объекты и отзывы управляются через админку Django, на сайте показываются только активные
- Галерея объекта: несколько фото, при загрузке уменьшаются до 1600 px и поворачиваются по EXIF
- Форма заявки: проверка телефона, согласие на обработку персональных данных, защита от спама (скрытое поле и лимит запросов в nginx)
- Уведомление о новой заявке в Telegram; сбой Telegram не мешает сохранить заявку
- Заявки старше года удаляются автоматически (срок из политики обработки данных)
- SEO: мета-теги, Open Graph, `sitemap.xml`, `robots.txt`, разметка организации

## Стек

- **Backend:** Python 3.12, Django 5.2, PostgreSQL 17
- **Frontend:** шаблоны Django, Bootstrap 5
- **Инфраструктура:** Docker Compose, gunicorn, nginx, Let's Encrypt, VPS на Ubuntu 24.04
- **CI/CD:** GitHub Actions — проверки на PostgreSQL и автоматический деплой; Dependabot
- **Качество:** pytest, ruff, pre-commit
- **Зависимости:** uv

## Архитектура

```
браузер → nginx ─┬─ /static/, /media/ → файлы из volume
                 └─ остальное → gunicorn → Django → PostgreSQL
```

Локально nginx слушает порт 80. На сервере `docker-compose.https.yml` добавляет порт 443 и certbot, HTTP перенаправляется на HTTPS. Снаружи доступен только nginx: порты Django и базы не опубликованы.

## Деплой

```
мерж в main → проверки → SSH на сервер → копия базы и фото → git pull → пересборка → проверка, что сайт отвечает
```

- Выкатка идёт отдельным SSH-ключом, который умеет только запускать `scripts/deploy.sh`.
- Копия базы и фото (`scripts/backup.sh`) делается каждую ночь и перед каждой выкаткой, хранится 7 дней.
- Сертификат продлевается автоматически.

Настройка сервера с нуля и восстановление из копии: [docs/deploy.md](docs/deploy.md).

## Запуск в Docker

Нужен только Docker.

```bash
git clone https://github.com/GlebTrifonov/ssk-site.git
cd ssk-site
cp .env.example .env
```

Заполните в `.env` `SECRET_KEY`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`. Переменные Telegram можно оставить пустыми — уведомления будут выключены.

```bash
docker compose up -d --build
docker compose exec web uv run --no-dev python manage.py createsuperuser
```

Миграции применяются сами при старте `web`. Если вторая команда сообщает, что таблицы нет, подождите несколько секунд и повторите.

Сайт: http://localhost. Админка: http://localhost/ и дальше значение `ADMIN_URL` из `.env`.

## Локальная разработка

Нужен [uv](https://docs.astral.sh/uv/). Без `DATABASE_URL` используется SQLite.

```bash
uv sync
uv run pre-commit install    # ruff и pytest перед каждым коммитом
cp .env.example .env    # заполнить SECRET_KEY
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

## Тесты и линтер

После `pre-commit install` проверки запускаются сами при каждом `git commit`; если что-то упало, коммит не создаётся. Вручную по всему проекту:

```bash
uv run pre-commit run --all-files
```

Или по отдельности:

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

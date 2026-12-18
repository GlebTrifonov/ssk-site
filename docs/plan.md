# План проекта

## 1. Каркас: uv, Django, ruff, pytest, git, .env

- [x] uv + Django, `uv sync`
- [x] `startproject config .`, `migrate`
- [x] Имя проекта в `pyproject.toml`
- [x] `.gitignore` (venv, db.sqlite3, .idea)
- [x] ruff (линтер + форматтер)
- [x] pytest + pytest-django
- [x] `.env` + `.env.example`, секреты из settings.py
- [x] Первый коммит

## 2. Модели и админка

- [x] Service, Project, Review, Lead
- [x] Регистрация в админке, `createsuperuser`

## 3. Pillow: загрузка фото, миниатюры

- [x] Работа через ветки и PR (с этого этапа)
- [x] Pillow, `MEDIA_ROOT` / `MEDIA_URL`, `media/` в `.gitignore`
- [x] Фото у `Service` (`ImageField`)
- [x] Галерея объекта: модель `ProjectImage` (несколько фото на объект), inline в админке
- [x] Отдача media в режиме разработки
- [x] Миниатюры: уменьшение фото при сохранении (оригинал ужимается до 1600 px, отдельные миниатюры не нужны)

## 4. Страницы и шаблоны, Bootstrap

- [x] Приложение `pages`, первая страница: view → url → template
- [x] Базовый шаблон `base.html`, наследование (`extends`, `block`)
- [x] Bootstrap 5 через CDN
- [x] Шапка и подвал
- [x] Главная: «Наши услуги» карточками (из БД, только активные)
- [x] Главная: блок «Кто мы»
- [x] Объекты карточками: первое фото, `prefetch_related`
- [x] Отзывы карточками
- [x] Статика: свой CSS, логотип (`STATIC`, `{% static %}`)

## 5. Форма заявки + уведомление в Telegram

- [x] `LeadForm` (`ModelForm`) в `leads/forms.py`
- [x] View заявки (`CreateView`): GET — пустая форма, POST — валидация, сохранение, redirect
- [x] Шаблон формы и URL `/lead/`: `{% csrf_token %}`, поля, ошибки
- [x] Bootstrap для полей формы (`widgets`), ссылка на форму в шапке
- [x] Сообщение «Заявка отправлена» (`messages`, `SuccessMessageMixin`)
- [x] Telegram-бот: токен и chat_id в `.env`
- [x] Отправка уведомления о новой заявке (`requests`), ошибка Telegram не ломает заявку

## 6. Тесты моделей и формы

- [x] Структура: `tests/` в приложениях, `test_*.py` по темам
- [x] Тесты формы `LeadForm`: валидный и невалидный телефон
- [x] Тесты `LeadCreateView`: GET, POST (сохраняет и redirect), невалидный телефон не сохраняется
- [x] Telegram выключен во всех тестах (`conftest.py`, autouse)
- [x] Тест Telegram через mock: сообщение уходит, сбой не ломает заявку
- [x] Тест главной: только активные услуги, объекты и отзывы

## 7. Docker + docker-compose + gunicorn + PostgreSQL

- [x] Docker Desktop установлен (`docker --version`, `docker compose version`)
- [x] `Dockerfile`: образ сайта (Python 3.12 + uv + зависимости + код)
- [x] `.dockerignore`: без `.venv`, `.env`, `db.sqlite3`, `media/`
- [x] gunicorn вместо `runserver` в контейнере
- [x] `docker-compose.yml`: `web` + `db` (PostgreSQL), volume для данных базы
- [x] Настройки базы из `.env` (`DATABASE_URL`), драйвер `psycopg`
- [x] `migrate` и `createsuperuser` в контейнере
- [x] Статика: `STATIC_ROOT`, `collectstatic`
- [x] nginx в compose: reverse proxy к gunicorn, отдача `/static/` и `/media/` (вместо whitenoise)
- [x] Media в volume
- [x] Тесты проходят на PostgreSQL

## 8. GitHub Actions (ruff + pytest на каждый пуш)

- [x] Workflow `.github/workflows/ci.yml`: запуск на push и pull request
- [x] Job: checkout, uv, Python 3.12, `uv sync --locked`
- [x] `ruff check` и `ruff format --check`
- [x] `pytest` на PostgreSQL (service container)
- [x] Зелёная галочка в PR, бейдж CI в README

## 9. Запуск: подготовка, вёрстка, деплой

### 9.1 Подготовка (бэк)

- [x] `ALLOWED_HOSTS` и `CSRF_TRUSTED_ORIGINS` из `.env`
- [x] `DEBUG=False` в Docker, настройки HTTPS (`SECURE_*`, cookie) из `.env`
- [x] gunicorn: `--workers` и `--timeout`
- [x] `collectstatic` при старте контейнера
- [x] Согласие на обработку персональных данных: поле `Lead`, обязательная галочка, тесты, страница политики (текст политики — от компании, до запуска)
- [x] Защита формы от спама: honeypot, ограничение частоты (nginx `limit_req` на `/lead/`)
- [x] Логи: `LOGGING` в консоль, уровень из `.env`, ротация логов Docker
- [x] Бэкап базы: `pg_dump` вручную, проверка восстановления, рецепт в README
- [x] `migrate` при старте контейнера, `web` ждёт healthcheck `db`

### 9.2 Вёрстка по макету В (Минимал)

- [x] Цвета и шрифт в переменных CSS
- [x] Шапка и подвал
- [x] Первый экран с формой заявки
- [x] Услуги, объекты, отзывы
- [x] Якоря в меню на секции главной, закреплённая шапка
- [x] Проверка на телефоне

### 9.2.1 Перед деплоем: защита и мелочи

- [x] Лимит на вход в админку в nginx (`location ~ /login/$`, 429)
- [x] Адрес админки из `.env` вместо `/admin/` (`ADMIN_URL`)
- [x] `restart: unless-stopped` у сервисов
- [x] Число воркеров gunicorn из `.env` (на VPS с 1 ГБ — 2)
- [x] `ManifestStaticFilesStorage`: хеш в имени CSS/JS
- [x] `favicon.ico`
- [x] `client_max_body_size` в nginx: фото больше 1 МБ в админке (было 413, теперь до 50 МБ на запрос)
- [x] Текст политики обработки персональных данных (данные от компании, ветка `feature/privacy-policy`)
- [x] Команда `delete_old_leads`: удаляет заявки старше 1 года (срок из политики)
- [ ] От компании: настоящие объекты с фото, согласие авторов отзывов

### 9.2.2 SEO-минимум до деплоя

- [x] `<title>` и `<meta name="description">` на страницах (блоки в `base.html`)
- [x] Open Graph: превью ссылки в Telegram/Viber
- [x] `robots.txt`
- [x] `sitemap.xml` (`django.contrib.sitemaps`)
- [x] Разметка организации (JSON-LD `LocalBusiness`), `width`/`height` у картинок
- [ ] После деплоя: Google Search Console, Яндекс Вебмастер; от компании — карточки в Яндекс Бизнес и Google Business Profile

### 9.2.3 Перед деплоем: итоги аудита (ветка `feature/prelaunch-fixes`)

- [x] Поворот фото по EXIF при сохранении (`ImageOps.exif_transpose`), тест
- [x] Страницы 404 и 500 (`500.html` без `{% url %}` и базы), тест
- [x] `max_length` у `Lead.message` (лимит сообщения Telegram — 4096)
- [x] Админка заявок: `consent` только для чтения и в `list_display`
- [x] nginx: `expires` для `/static/`, `gzip`
- [x] Уборка: `MAILERS` в settings, пустые заглушки, `static/img/logo.svg`
- [x] `Service.image` удалено (миграция `RemoveField`)

До боевого запуска:

- [ ] Миниатюры для карточек объектов (сейчас в карточку 280×180 грузится фото 1600 px)
- [ ] Контейнер не от root (`USER` в `Dockerfile`)
- [ ] Мониторинг ошибок (письма `ADMINS` или Telegram) и проверка доступности (UptimeRobot)
- [x] CI: `makemigrations --check --dry-run`; Dependabot
- [x] nginx: `server_tokens off`
- [x] nginx: редирект http → https (PR #44)
- [ ] nginx: один вариант адреса (с www или без) — когда будет домен компании

### 9.3 Staging: VPS + DuckDNS

- [x] VPS, SSH-доступ, Docker на сервере
- [x] Тот же compose на сервере, HTTPS (Let's Encrypt) в конфиге nginx (PR #44)
- [x] Включить `SECURE_*` и cookie в `.env` сервера (HSTS сначала `3600`), `check --deploy` без предупреждений
- [x] Перенос данных и фото (`dumpdata` / `loaddata`)
- [x] Копия базы и фото по расписанию, последние 7 дней (PR #45, #46); копия на ПК — вручную через `scp`
- [x] `cron`: `delete_old_leads` раз в день; чат Telegram чистить вручную
- [x] Автодеплой после мержа в `main` (PR #47)
- [x] Токен бота не попадает в лог при ошибке (PR #48)
- [x] Закрыть staging от поисковиков — решено не делать, пока ссылка нигде не опубликована

До боевого запуска (обязательно):

- [ ] Копия на ПК по расписанию, а не вручную
- [ ] Проверка доступности сайта (UptimeRobot): 17.12 сервер был недоступен из-за сети хостера, узнали случайно

Потом:

- [ ] Python 3.13 (PR #38 от Dependabot)
- [ ] CI собирает образ и кладёт в GHCR, сервер только скачивает (сейчас образ собирается на сервере с 1 ГБ памяти)
- [ ] Jenkins — тренировка на ПК в Docker, для общего понимания

### 9.4 Боевой запуск

- [ ] Домен на компанию, привязка к серверу, Telegram на компанию

## 10. Потом: немного JS (галерея), SEO-основы

- [ ] Отдельная страница объекта (`/projects/<id>/`, `get_object_or_404`) и галерея всех фото
- [ ] Кнопка «Скопировать» для почты в подвале
- [ ] Статус заявки в админке (новая / в работе / закрыта)
- [ ] SEO: `sitemap.xml`, `robots.txt`, мета-теги

## Следующий проект: сайт многофункционального здания (фулстек)

- [ ] Начать после выпуска ССК (этапы 1-10)
- [ ] Стек: Django + DRF (API) + Next.js (SSR), всё в одном docker-compose
- [ ] Идеи: арендаторы, помещения, фильтры, карта этажей, возможно бронирование

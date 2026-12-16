# Деплой на VPS (staging, этап 9.3)

Шпаргалка: шаги по порядку, команды целиком. Отмечай `[x]` по ходу, чтобы видеть, где остановился.

Сервер: CloudVPS.by, тариф Micro (1 ядро, 1 ГБ, 15 ГБ), Ubuntu 24.04.
Обозначения: `<IP>` — адрес сервера из письма хостера, `<домен>` — адрес на DuckDNS, например `ssk-teplo.duckdns.org`.

Где выполнять команду, подписано над блоком:
- **ПК** — PowerShell на твоём компьютере;
- **сервер** — терминал после `ssh` на VPS.

## Карта

1. Вход по SSH-ключу
2. Пользователь `deploy`, запрет входа по паролю
3. Firewall
4. Swap
5. Docker
6. Домен на DuckDNS
7. Код и `.env`, первый запуск по HTTP
8. HTTPS
9. Боевые настройки в `.env`, `check --deploy`
10. Закрыть staging от поисковиков — **отдельная задача в коде**
11. Перенос данных и фото (если нужно)
12. Бэкапы по расписанию
13. `delete_old_leads` по расписанию

В конце: как обновлять сайт и полезные команды.

---

## 1. Вход по SSH-ключу

**Зачем:** пароль можно подобрать, ключ — нет. Ключ — пара файлов: закрытый остаётся на ПК, открытый кладём на сервер.

- [ ] Создать ключ. На вопрос о пути — Enter; парольную фразу лучше задать.

ПК:
```powershell
ssh-keygen -t ed25519 -C "ssk-vps"
```

- [ ] Первый вход под root с паролем из письма хостера. На вопрос `Are you sure you want to continue connecting` — `yes`.

ПК:
```powershell
ssh root@<IP>
```

- [ ] Выйти (`exit`) и положить открытый ключ на сервер. Спросит пароль root последний раз.

ПК:
```powershell
type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh root@<IP> "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
```

- [ ] Проверить: `ssh root@<IP>` пускает без пароля root (парольную фразу ключа спросит, если задавал).

## 2. Пользователь `deploy`, запрет входа по паролю

**Зачем:** под root любая ошибка в команде бьёт по всей системе. Работаем под обычным пользователем, `sudo` — когда нужно.

- [ ] Обновить систему.

сервер:
```bash
apt update && apt upgrade -y
```

- [ ] Создать пользователя, дать `sudo`, скопировать ему ключ.

сервер:
```bash
adduser deploy
usermod -aG sudo deploy
mkdir -p /home/deploy/.ssh
cp ~/.ssh/authorized_keys /home/deploy/.ssh/
chown -R deploy:deploy /home/deploy/.ssh
chmod 700 /home/deploy/.ssh && chmod 600 /home/deploy/.ssh/authorized_keys
```

- [ ] **В новом окне PowerShell**, не закрывая старое: `ssh deploy@<IP>` пускает. Если не пускает — чинить из старого окна.

- [ ] Запретить вход по паролю и под root.

сервер:
```bash
printf "PasswordAuthentication no\nPermitRootLogin no\n" > /etc/ssh/sshd_config.d/99-hardening.conf
systemctl reload ssh
```

- [ ] Ещё раз в новом окне: `ssh deploy@<IP>` пускает, `ssh root@<IP>` — нет. Дальше всё под `deploy`.

## 3. Firewall

**Зачем:** снаружи открыты только SSH и сайт.

сервер:
```bash
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status
```

Важно: порты, которые Docker публикует через `ports:`, ufw **не закрывает**. Поэтому в `docker-compose.yml` у `db` и `web` нет `ports:` — снаружи виден только nginx.

## 4. Swap

**Зачем:** 1 ГБ памяти мало для `docker compose build`. Swap — запасная «память» на диске, медленная, но сборка не упадёт.

сервер:
```bash
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
free -h
```

`free -h` должен показать строку `Swap: 2.0Gi`.

## 5. Docker

сервер:
```bash
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker deploy
```

- [ ] Выйти (`exit`) и зайти снова, чтобы группа `docker` применилась. Проверить:

сервер:
```bash
docker compose version
docker run --rm hello-world
```

## 6. Домен на DuckDNS

**Зачем:** Let's Encrypt выдаёт сертификат на домен, не на IP. DuckDNS — бесплатный поддомен для staging. Боевой домен компании — этап 9.4.

- [ ] Войти на duckdns.org, создать поддомен, в поле `current ip` вписать `<IP>`, нажать `update ip`.
- [ ] Проверить, что домен указывает на сервер:

ПК:
```powershell
nslookup <домен>
```

## 7. Код и `.env`, первый запуск по HTTP

сервер:
```bash
cd ~
git clone https://github.com/GlebTrifonov/ssk-site.git
cd ssk-site
cp .env.example .env
```

- [ ] Сгенерировать `SECRET_KEY`:

сервер:
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(50))"
```

- [ ] Заполнить `.env` (`nano .env`, сохранить — `Ctrl+O`, Enter, выйти — `Ctrl+X`). Пока HTTPS нет, `SECURE`-настройки выключены, иначе сайт уйдёт в редирект на несуществующий https.

```env
SECRET_KEY=<сгенерированный>
DEBUG=False
ALLOWED_HOSTS=<домен>
CSRF_TRUSTED_ORIGINS=https://<домен>
POSTGRES_DB=ssk
POSTGRES_USER=ssk
POSTGRES_PASSWORD=<длинный случайный, той же командой, что SECRET_KEY>
TELEGRAM_BOT_TOKEN=<токен>
TELEGRAM_CHAT_ID=<id чата>
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
SECURE_SSL_REDIRECT=False
SECURE_HSTS_SECONDS=0
ADMIN_URL=<свой секретный, например panel-xxxx/>
WEB_CONCURRENCY=2
LOG_LEVEL=INFO
```

- [ ] Собрать и запустить. Первая сборка на 1 ГБ — несколько минут.

сервер:
```bash
docker compose up -d --build
docker compose ps
docker compose logs web --tail 50
```

У всех трёх сервисов статус `running`, у `db` — `(healthy)`.

- [ ] Создать суперпользователя для админки:

сервер:
```bash
docker compose exec web uv run --no-dev python manage.py createsuperuser
```

- [ ] Открыть `http://<домен>` — сайт; `http://<домен>/<ADMIN_URL>` — админка.

Форма заявки по HTTP может не отправляться: в `CSRF_TRUSTED_ORIGINS` уже стоит https. Это нормально до шага 8.

## 8. HTTPS

**Как устроено.** `docker-compose.https.yml` дополняет основной compose: открывает порт 443, подключает `nginx/https.conf` и добавляет `certbot`. Локально этот файл не используется. Сертификат всегда называется `site`, поэтому домен в конфиге nginx не прописан.

- [ ] Забрать код и включить дополнение. Дальше обычные команды `docker compose` сами берут оба файла.

сервер, в `~/ssk-site`:
```bash
git pull
echo 'COMPOSE_FILE=docker-compose.yml:docker-compose.https.yml' >> .env
```

- [ ] Получить сертификат. nginx на минуту останавливаем: certbot сам отвечает на порту 80. Команда принимает условия Let's Encrypt.

сервер:
```bash
docker compose stop nginx
docker compose run --rm -p 80:80 certbot certonly --standalone --cert-name site -d <домен> --agree-tos --register-unsafely-without-email
```

Ждём `Successfully received certificate`.

- [ ] Проверить конфиг и запустить:

сервер:
```bash
docker compose run --rm nginx nginx -t
docker compose up -d
```

- [ ] `https://<домен>` открывается с замком, `http://<домен>` перекидывает на https.

- [ ] Проверить продление без настоящего запроса:

сервер:
```bash
docker compose run --rm certbot renew --webroot -w /var/www/certbot --dry-run
```

- [ ] Продление по расписанию. Сертификат живёт 90 дней, certbot сам решает, пора ли. `crontab -e`, добавить строку:

```
0 5 * * * cd /home/deploy/ssk-site && docker compose run --rm -T certbot renew --webroot -w /var/www/certbot --quiet && docker compose exec -T nginx nginx -s reload
```

## 9. Боевые настройки в `.env`, `check --deploy`

После того как `https://<домен>` открывается:

```env
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_SSL_REDIRECT=True
SECURE_HSTS_SECONDS=3600
```

HSTS сначала на час: браузер запомнит «только https» на это время. Если с HTTPS что-то не так, через час всё вернётся. Большое значение ставят, когда всё проверено.

сервер:
```bash
docker compose up -d --force-recreate web
docker compose exec web uv run --no-dev python manage.py check --deploy
```

Ожидаем `System check identified no issues`. Локально с такими значениями проверено 2026-12-11.

## 10. Закрыть staging от поисковиков — отдельная задача в коде

Staging не должен попасть в выдачу. `robots.txt` с `Disallow: /` — только просьба. Надёжнее пароль на весь сайт в nginx (`auth_basic`). Решим вместе с HTTPS.

## 11. Перенос данных и фото (если нужно)

Сейчас в локальной базе тестовые данные. Настоящие объекты даст компания, их можно сразу внести через админку на сервере. Перенос — только если локальные данные нужны.

ПК, в папке проекта, при запущенном локальном compose:
```powershell
docker compose exec db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc -f /tmp/ssk.dump'
docker compose cp db:/tmp/ssk.dump .\ssk.dump
docker compose cp web:/app/media .\media_backup
scp .\ssk.dump deploy@<IP>:~/
scp -r .\media_backup deploy@<IP>:~/
```

Дамп не через `>`: PowerShell 5 при перенаправлении портит двоичный файл.

сервер, в `~/ssk-site`:
```bash
docker compose cp ~/ssk.dump db:/tmp/ssk.dump
docker compose exec db sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists /tmp/ssk.dump'
docker compose cp ~/media_backup/. web:/app/media
```

## 12. Бэкапы по расписанию

**Зачем:** volume с базой живёт на одном диске. Удалил volume, сломался диск, ошибся с командой — данных нет.

- [ ] Скрипт `scripts/backup.sh`: дамп базы и архив фото с датой в имени в `~/backups`, старше 7 дней — удалить. Если копия не удалась, старые остаются.

сервер, в `~/ssk-site`:
```bash
sh scripts/backup.sh && ls -lh ~/backups
```

- [ ] Расписание: `crontab -e`, добавить строку (каждый день в 03:00):

```
0 3 * * * sh /home/deploy/ssk-site/scripts/backup.sh >> /home/deploy/backup.log 2>&1
```

- [ ] Копия вне сервера: забирать на ПК. Копия на том же диске не спасает, если пропал сам сервер. В копиях лежат заявки, поэтому папка — вне репозитория.

ПК:
```powershell
New-Item -ItemType Directory -Force D:\dev\ssk-backups
scp "deploy@<IP>:backups/ssk-*" D:\dev\ssk-backups\
```

- [ ] Проверить восстановление в отдельную временную базу, рабочую не трогаем. Бэкап, из которого ни разу не восстанавливали, — не бэкап.

сервер, в `~/ssk-site`:
```bash
docker compose exec -T db sh -c 'createdb -U "$POSTGRES_USER" restore_test'
docker compose exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d restore_test --exit-on-error' < "$(ls -t ~/backups/ssk-*.dump | head -1)"
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d restore_test -c "select count(*) from projects_project"'
docker compose exec -T db sh -c 'dropdb -U "$POSTGRES_USER" restore_test'
```

- [ ] Восстановить фото, если понадобится (файлы с теми же именами перезапишутся):

сервер, в `~/ssk-site`:
```bash
docker compose exec -T web tar -xzf - -C /app < "$(ls -t ~/backups/ssk-media-*.tar.gz | head -1)"
```

## 13. `delete_old_leads` по расписанию

Срок хранения заявок из политики — 1 год. Команда удаляет старые, cron запускает её раз в день.

`crontab -e`, добавить строку (каждый день в 04:00):
```
0 4 * * * cd /home/deploy/ssk-site && docker compose exec -T web uv run --no-dev python manage.py delete_old_leads >> /home/deploy/delete_old_leads.log 2>&1
```

Чат Telegram с заявками чистить вручную.

---

## Как обновляется сайт

Сам, после мержа в `main`: GitHub Actions прогоняет проверки (`check`), затем `deploy` заходит на сервер по SSH и запускает `scripts/deploy.sh`. Скрипт делает копию базы и фото, забирает код, пересобирает контейнеры. Последний шаг проверяет, что сайт отвечает.

Миграции и `collectstatic` выполняются при старте `web` (они в `CMD` в `Dockerfile`). Пока `web` запускается, сайт несколько секунд отдаёт 502.

`.env` автодеплой не меняет: новую настройку сначала добавить на сервере руками.

### Настройка (один раз)

Отдельный ключ только для выкатки. Не использовать свой личный.

ПК:
```powershell
ssh-keygen -t ed25519 -N '""' -C "github-deploy" -f D:\dev\ssk-secrets\deploy_key
```

Открытый ключ — на сервер, в `~/.ssh/authorized_keys`, одной строкой. `command=` означает, что этот ключ умеет только запускать выкатку:
```
restrict,command="sh /home/deploy/ssk-site/scripts/deploy.sh" ssh-ed25519 AAAA... github-deploy
```

Закрытый ключ — в GitHub, секрет `DEPLOY_SSH_KEY`.

### Если автодеплой не сработал

сервер:
```bash
sh ~/ssk-site/scripts/deploy.sh
```

## Полезные команды

сервер, в `~/ssk-site`:

| Команда | Что делает |
|---|---|
| `docker compose ps` | какие контейнеры работают |
| `docker compose logs web --tail 100 -f` | логи Django, `Ctrl+C` — выйти |
| `docker compose restart web` | перезапустить Django |
| `docker compose exec web sh` | зайти внутрь контейнера |
| `docker compose exec db psql -U ssk -d ssk` | консоль базы |
| `df -h`, `free -h` | место на диске, память |

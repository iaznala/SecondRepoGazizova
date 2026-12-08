# Практическая работа №12 — Docker

**Тема:** Формирование Docker-файла. Демонстрация работы на сценариях.

Продолжение Event Planner (FastAPI + Beanie + MongoDB + Jinja2). Код приложения оставлен из практики №11.

## Содержимое

- `Dockerfile` — образ приложения Python и запуск Uvicorn на порту 8080.
- `.dockerignore` — исключение служебных и секретных файлов из контекста сборки.
- `compose.yaml` — два сервиса: `api` и `database` (MongoDB), том `mongo_data`.
- `.env.prod.example` — шаблон переменных окружения.
- `requirements.txt` — зависимости, необходимые приложению.

## Команды в Git Bash (Windows)

```bash
cd /d/SecondRepoGazizova/Practice-12
docker --version
docker compose version
docker info
cp .env.prod.example .env.prod
docker build -t event-planner-api:practice12 .
docker pull mongo:8.0
docker compose up -d --build
docker compose ps
docker compose logs --tail=30 api
curl -i http://localhost:8080/event/
```

UI: http://localhost:8080/ui/ ; документация: http://localhost:8080/docs

### Сценарий проверки API

```bash
curl -i http://localhost:8080/event/
curl -i -X POST http://localhost:8080/user/signup -H 'Content-Type: application/json' -d '{"email":"docker12@example.com","password":"Test12345"}'
curl -i -X POST http://localhost:8080/event/new -H 'Content-Type: application/json' -d '{"title":"Docker test","image":"https://example.com/image.png","description":"Practice 12","tags":["docker","fastapi"],"location":"Ufa"}'
curl -i http://localhost:8080/event/
```

Пользователь и событие тестовые. Для повторного запуска регистрация с тем же email вернёт 409 — это нормально.

## Остановка

```bash
docker compose down
```

Команда `docker compose down` останавливает контейнеры, но **не удаляет** данные MongoDB из именованного тома. Не применяйте `docker compose down -v`, если хотите сохранить данные.

## Важно

- Docker Desktop должен быть установлен и запущен.
- Для проверки используйте порт 8080; при конфликте остановите ранее запущенный Uvicorn.
- `DATABASE_URL` указывает на имя сервиса `database`, а не `localhost`, потому что API выполняется внутри другого контейнера.
- `.env.prod` исключён из Git; в репозиторий помещаем лишь `.env.prod.example`.
- Инструкции методички основаны на более старой структуре проекта (`python main.py`). Здесь корректно запускается `app.main:app`.

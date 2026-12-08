# Практическая работа №9 — Компонентная структура приложения FastAPI

**Тема:** Создание структуры приложения с компонентами кодовой базы.

В практике №8 логика маршрутов, моделей и базы данных находилась в нескольких файлах. В №9 проект разделён на независимые компоненты: API, схемы, модели БД, репозитории, сервисы и настройки. Используется тот же учебный планировщик мероприятий FastAPI + MongoDB + Beanie.

## Структура

```text
app/
  main.py                 # точка входа; регистрация роутеров и lifespan
  api/events.py           # HTTP-маршруты событий
  api/users.py            # HTTP-маршруты пользователей
  core/config.py          # конфигурация из .env
  db/connection.py        # инициализация MongoDB и Beanie
  models/event.py         # документ MongoDB Event
  models/user.py          # документ MongoDB User
  schemas/event.py        # входные схемы создания/изменения событий
  schemas/user.py         # схема регистрации и входа
  repositories/           # запросы к MongoDB
  services/               # бизнес-логика и обработка ошибок
 tests/test_structure.py  # тесты маршрутов, схем, хеширования
```

Путь запроса: **HTTP → API → Service → Repository → MongoDB**.

## Запуск в Git Bash (Windows)

```bash
cd /d/SecondRepoGazizova/Practice-9
python -m venv venv
source venv/Scripts/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -m pytest -q
uvicorn app.main:app --reload --port 8080
```

MongoDB Server должен быть запущен. Для проверки: `sc.exe query MongoDB`.

Swagger UI: http://127.0.0.1:8080/docs

## API

| Метод | URL | Действие |
|---|---|---|
| POST | `/event/new` | Создать событие |
| GET | `/event/` | Список событий |
| GET | `/event/{id}` | Событие по ID |
| PUT | `/event/{id}` | Изменить |
| DELETE | `/event/{id}` | Удалить |
| POST | `/user/signup` | Регистрация |
| POST | `/user/signin` | Вход |

### Пример POST /event/new

```json
{
  "title": "FastAPI Book Launch",
  "image": "https://example.com/image.png",
  "description": "Testing modular application",
  "tags": ["python", "fastapi"],
  "location": "Ufa"
}
```

## Отличие от практики №8

В практике №9 **не добавляется новая технология БД**. Главное изменение — разделение ответственности между компонентами: обработчики HTTP не содержат запросов к MongoDB, а сервисы не управляют роутингом. Регистрация хранит хеш пароля, а не его открытый текст. Старые учебные записи пользователей из практики №8 не мигрируют — для №9 используется отдельная БД `planner_practice9`.

## GitHub

Добавлять файлы в папку `Practice-9` уже существующего репозитория `SecondRepoGazizova`, не перезаписывая `Practice-8`.

```bash
git add Practice-9/
git commit -m "Practice 9: component based FastAPI architecture"
git push origin main
```

Эти три команды запускаются из `/d/SecondRepoGazizova` **после** проверки проекта.

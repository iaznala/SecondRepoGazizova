# Практическая работа №10 — интерфейс на Jinja2

**Дисциплина:** Сетевые технологии  
**Тема:** Создание интерфейса пользователя (UI) на основе шаблонизатора Jinja.

Продолжение проекта практики №9. Существующие API, компоненты и MongoDB сохранены; добавлен веб-интерфейс с HTML-шаблонами и CSS.

## Возможности
- `/ui` — список мероприятий, получаемый из MongoDB;
- `/ui/new` — HTML-форма создания мероприятия;
- `/ui/{id}` — подробная страница;
- `/ui/{id}/edit` — редактирование через форму;
- удаление мероприятия через POST-форму;
- наследование Jinja2-шаблонов через `extends` и `block`, вывод коллекции через `for`, пустое состояние через `if`;
- `/docs` — прежняя документация API.

## Новые компоненты
```text
app/api/web.py             # HTML-маршруты и обработка форм
app/templates/base.html    # базовый шаблон
app/templates/events.html  # список мероприятий
app/templates/form.html    # создание и редактирование
app/templates/detail.html  # карточка мероприятия
app/static/styles.css      # оформление страниц
tests/test_ui.py           # тесты UI-структуры
```

## Запуск в Git Bash

```bash
cd /d/SecondRepoGazizova/Practice-10
source /d/planner/venv/Scripts/activate
python -m pip install -r requirements.txt
python -m pytest -q
uvicorn app.main:app --reload --port 8080
```

MongoDB должна быть запущена: `sc.exe query MongoDB`. При необходимости скопируйте `.env.example` в `.env` и измените `DATABASE_URL` (локально, файл `.env` не коммитится). По умолчанию используется `mongodb://localhost:27017/planner_practice9` — та же база, что в практике №9.

Откройте **http://127.0.0.1:8080/ui**. Корневой URL `/` перенаправляет на интерфейс. Для проверки создайте мероприятие, измените его и удалите. В Swagger прежние REST API по-прежнему доступны по `/docs`.

**Важно:** это учебный интерфейс без разграничения прав доступа и CSRF-защиты; не размещайте его как общедоступный сервис без доработки безопасности.

## GitHub
Из корня `/d/SecondRepoGazizova`:
```bash
git add Practice-10/
git status
git commit -m "Practice 10: Jinja2 user interface"
git push origin main
```

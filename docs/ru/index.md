# Добро пожаловать в Routly!

**Routly** — это современный, легковесный и модульный микрофреймворк на Python, созданный для разработки высокопроизводительных **веб-приложений и REST API**.

Построенный на базе стандарта WSGI без лишних накладных расходов, Routly объединяет в себе выразительную маршрутизацию, автоматическое согласование контента (content negotiation), надежные механизмы безопасности и интерактивную среду для разработчика.

---

## Ключевые возможности

- **Быстрая и наглядная маршрутизация:** Удобные декораторы (`@app.get`, `@app.post` и др.) и динамические параметры путей (`/users/{id}`).
- **Полноценная поддержка REST API:** Автоматическая сериализация словарей (`dict`) и списков (`list`) в формат `application/json`, а также поддержка кортежей со статус-кодами (`return {"success": True}, 201`).
- **Готовый стек Middleware:** Встроенная защита от CSRF, Clickjacking, MIME-sniffing, атак на Host header, криптографически подписанные cookie-сессии и сжатие GZip.
- **Интерактивный дебаггер на Tailwind CSS:** Удобный экран ошибок с просмотром заголовков запроса, стека вызовов и копированием traceback в буфер обмена одним кликом.
- **Шаблонизатор Jinja2 и WhiteNoise:** Поддержка наследования шаблонов, хелперы безопасности (`csrf_input`) и быстрая отдача статических файлов.
- **Соответствие стандарту WSGI:** Работает без доработок с Gunicorn, uWSGI, Waitress и любыми другими совместимыми серверами.

---

## Установка

Routly доступен в каталоге PyPI. Установите его с помощью `pip`:

```bash
pip install routly
```

Для установки вместе с зависимостями разработки и тестирования:

```bash
pip install "routly[dev]"
```

---

## Быстрый старт (Quickstart)

Создайте файл `main.py`:

```python
from routly import RoutlyApp, Request

app = RoutlyApp()

@app.get("/")
def home(request: Request) -> str:
    return "<h1>Добро пожаловать в Routly!</h1>"

@app.get("/hello/{name}")
def greet(request: Request, name: str) -> str:
    return f"Привет, {name}!"

@app.get("/api/items")
def list_items(request: Request) -> list:
    return [
        {"id": 1, "title": "Изучить Routly", "done": True},
        {"id": 2, "title": "Создать REST API", "done": False},
    ]

@app.post("/api/items")
def create_item(request: Request) -> tuple:
    payload = request.json or {}
    return {"status": "created", "item": payload}, 201

if __name__ == "__main__":
    from wsgiref.simple_server import make_server

    print("Сервер запущен: http://127.0.0.1:8000")
    with make_server("127.0.0.1", 8000, app) as server:
        server.serve_forever()
```

Запустите сервер:

```bash
python main.py
```

Откройте адрес `http://127.0.0.1:8000` в браузере или проверьте API через утилиту `curl`:

```bash
curl http://127.0.0.1:8000/api/items
```

# Маршрутизация и представления (Routing & Views)

Routly предоставляет лаконичный и быстрый механизм маршрутизации, сопоставляющий входящие HTTP-запросы с соответствующими функциями-обработчиками (views).

---

## Декораторы методов

Основной способ объявления маршрутов — использование специализированных декораторов экземпляра `RoutlyApp`:

```python
from routly import RoutlyApp, Request

app = RoutlyApp()

@app.get("/users")
def get_users(request: Request):
    return "Список пользователей"

@app.post("/users")
def create_user(request: Request):
    return "Создание пользователя"

@app.put("/users/{id}")
def update_user(request: Request, id: str):
    return f"Обновление пользователя {id}"

@app.patch("/users/{id}")
def partial_update_user(request: Request, id: str):
    return f"Частичное обновление {id}"

@app.delete("/users/{id}")
def delete_user(request: Request, id: str):
    return f"Удаление пользователя {id}"
```

### Маршруты с несколькими методами

Для обработки нескольких методов в рамках одной функции используйте общий декоратор `@app.route`:

```python
@app.route("/profile", methods=["GET", "POST"])
def profile(request: Request):
    if request.method == "POST":
        return "Профиль обновлен"
    return "Просмотр профиля"
```

---

## Динамические параметры путей

Параметры в фигурных скобках `{param_name}` в шаблоне URL автоматически извлекаются и передаются в функцию в качестве именованных аргументов:

```python
@app.get("/posts/{slug}")
def show_post(request: Request, slug: str):
    return f"Статья: {slug}"

@app.get("/categories/{category_id}/items/{item_id}")
def show_item(request: Request, category_id: str, item_id: str):
    return f"Категория: {category_id}, Товар: {item_id}"
```

---

## Объект запроса (Request)

Каждая функция-представление первым аргументом принимает объект `request` (на основе WebOb `Request`):

- `request.method`: Метод HTTP в верхнем регистре (`GET`, `POST`, `PUT` и т.д.).
- `request.path`: Путь запрошенного URL (например, `/api/items`).
- `request.GET`: Доступ к параметрам строки запроса (`?page=2`).
- `request.POST`: Данные, переданные через HTML-форму.
- `request.json`: Автоматически десериализованные данные JSON из тела запроса.
- `request.cookies`: Cookies клиента.
- `request.session`: Защищенный криптографической подписью словарь сессии (при включенном `SessionMiddleware`).
- `request.csrf_token`: Активный токен CSRF (при включенном `CsrfMiddleware`).

---

## Перенаправления (Redirects)

Для выполнения HTTP-перенаправления используйте функцию `redirect`:

```python
from routly import redirect

@app.get("/old-url")
def old_page(request: Request):
    return redirect("/new-url", status_code=301)
```

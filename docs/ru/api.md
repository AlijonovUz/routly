# Разработка REST API

Routly спроектирован с упором на максимальное удобство при создании современных REST API с автоматической сериализацией и встроенной иерархией исключений.

---

## Автоматическая сериализация JSON

Когда функция-обработчик возвращает Python `dict` или `list`, Routly автоматически преобразует результат в JSON и устанавливает заголовок `Content-Type: application/json`:

```python
@app.get("/api/products")
def get_products(request: Request) -> list:
    return [
        {"id": 101, "name": "Ноутбук", "price": 999.99},
        {"id": 102, "name": "Мышь", "price": 29.99},
    ]
```

---

## Возврат пользовательских статус-кодов

Чтобы вернуть данные с определенным кодом состояния HTTP, верните кортеж вида `(данные, код_состояния)`:

```python
@app.post("/api/products")
def create_product(request: Request) -> tuple:
    payload = request.json or {}
    new_product = {"id": 103, **payload}
    return new_product, 201
```

Также третьим элементом можно передать словарь пользовательских заголовков: `(данные, код_состояния, заголовки)`.

---

## Исключения HTTP и Abort

В модуле `routly.exceptions` собраны стандартные классы HTTP-исключений:

```python
from routly.exceptions import BadRequest, Unauthorized, Forbidden, NotFound, abort

@app.get("/api/products/{id}")
def get_product(request: Request, id: str):
    if not id.isdigit():
        raise BadRequest("Идентификатор товара должен быть числом.")

    if id != "101":
        raise NotFound("Товар не найден.")

    return {"id": int(id), "name": "Ноутбук"}
```

Либо воспользуйтесь функцией `abort`:

```python
@app.delete("/api/products/{id}")
def delete_product(request: Request, id: str):
    if not request.session.get("is_admin"):
        abort(403, "Требуются права администратора.")
    return {"deleted": True}
```

### Доступные исключения

| Исключение | Статус-код | Описание |
|---|---|---|
| `BadRequest` | 400 | Некорректные параметры или формат данных |
| `Unauthorized` | 401 | Отсутствуют данные аутентификации |
| `Forbidden` | 403 | Недостаточно прав для выполнения операции |
| `NotFound` | 404 | Запрошенный ресурс не найден |
| `MethodNotAllowed` | 405 | HTTP-метод не поддерживается для данного пути |
| `InternalServerError` | 500 | Необработанная ошибка сервера |

---

## Согласование контента (Content Negotiation)

При возникновении ошибки:
- Если клиент передал заголовок `Accept: application/json` или путь начинается с `/api/...`, Routly возвращает чистый структурированный JSON:
  ```json
  {
    "error": {
      "code": 404,
      "message": "Товар не найден."
    }
  }
  ```
- Если запрос отправлен из браузера и включен режим `DEBUG = True`, отображается интерактивный экран дебаггера с трассировкой стека.

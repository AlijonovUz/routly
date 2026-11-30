# Промежуточное ПО и безопасность (Middleware)

Routly реализует классическую луковую (onion) архитектуру middleware. Входящий запрос последовательно проходит сквозь компоненты сверху вниз, а исходящий ответ возвращается снизу вверх.

---

## Настройка Middleware

Список активных middleware и порядок их выполнения задаются в `settings.py`:

```python
MIDDLEWARE = [
    "routly.middleware.timing.ProcessTimeMiddleware",
    "routly.middleware.gzip.GZipMiddleware",
    "routly.middleware.security.SecurityMiddleware",
    "routly.middleware.cors.CorsMiddleware",
    "routly.middleware.session.SessionMiddleware",
    "routly.middleware.csrf.CsrfMiddleware",
]
```

---

## Встроенные Middleware

### 1. SecurityMiddleware

Обеспечивает комплексную защиту от распространенных веб-уязвимостей:
- **Проверка заголовка Host:** Сопоставляет домен запроса со списком `ALLOWED_HOSTS` для предотвращения Host-header атак.
- **X-Frame-Options:** Защищает от Clickjacking, блокируя отображение сайта во фреймах `<iframe>` (`DENY` или `SAMEORIGIN`).
- **X-Content-Type-Options:** Принудительно задает параметр `nosniff`.
- **Referrer-Policy:** Управляет передачей заголовка Referer на сторонние ресурсы.

### 2. CsrfMiddleware

Предотвращает атаки подделки межсайтовых запросов (CSRF) с использованием шаблона Double Submit Cookie:
- Генерирует криптографически стойкий токен и сохраняет его в cookie `routly_csrf`.
- Автоматически валидирует токен при методах `POST`, `PUT`, `PATCH`, `DELETE`.
- Поддерживает передачу токена через скрытое поле формы (`csrf_token`) или заголовок `X-CSRFToken`.

### 3. SessionMiddleware

Обеспечивает безопасное хранение состояния сессии на стороне клиента с криптографической подписью HMAC-SHA256:
- Доступен через свойство `request.session` как стандартный словарь.
- Все изменения автоматически сериализуются, подписываются с помощью `SECRET_KEY` и возвращаются в cookie клиенту.
- Очистка `request.session.clear()` приводит к удалению сессионной cookie.

```python
@app.get("/login")
def login(request: Request):
    request.session["user_id"] = 42
    return "Вы вошли в систему"

@app.get("/profile")
def profile(request: Request):
    user_id = request.session.get("user_id")
    return f"ID пользователя: {user_id}"
```

### 4. CorsMiddleware

Управляет механизмом Cross-Origin Resource Sharing (CORS) для взаимодействия с decoupled-фронтендами:
- Перехватывает preflight-запросы `OPTIONS` и возвращает разрешенные заголовки и методы.
- Поддерживает белый список доменов (`CORS_ALLOWED_ORIGINS`), передачу авторизационных cookies (`CORS_ALLOWED_CREDENTIALS`) и заголовок `Vary: Origin`.

### 5. GZipMiddleware

Сжимает тело ответа на лету для клиентов, передавших `Accept-Encoding: gzip`:
- Сжимает только те ответы, размер которых превышает порог `GZIP_MIN_LENGTH` (по умолчанию 200 байт).

### 6. ProcessTimeMiddleware

Измеряет время выполнения запроса с высокой точностью и добавляет диагностический заголовок `X-Process-Time` к ответу.

---

## Создание собственного Middleware

Унаследуйте класс от `BaseMiddleware`:

```python
from routly.middleware.base import BaseMiddleware
from routly import Request, Response
from typing import Optional

class CustomHeaderMiddleware(BaseMiddleware):
    def process_request(self, request: Request) -> Optional[Response]:
        # Верните Response для прерывания цепочки или None для продолжения
        return None

    def process_response(self, request: Request, response: Response) -> Response:
        response.headers["X-Powered-By"] = "Routly"
        return response
```

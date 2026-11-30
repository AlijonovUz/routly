# Справочник настроек (Settings Reference)

Routly автоматически подгружает параметры конфигурации из файла `settings.py` в корне проекта или из модуля, указанного в переменной окружения `ROUTLY_SETTINGS_MODULE`.

---

## Основные параметры

| Параметр | По умолчанию | Описание |
|---|---|---|
| `DEBUG` | `False` | Отображение подробного экрана дебаггера при ошибках. В продакшене обязательно должно быть `False`! |
| `SECRET_KEY` | `""` | Секретный ключ для криптографической подписи сессий и CSRF-токенов. |
| `ALLOWED_HOSTS` | `[]` | Белый список доменов для защиты от атак на заголовок Host (например, `['example.com', '127.0.0.1']`). |
| `MIDDLEWARE` | `[...]` | Список путей импорта middleware в порядке их выполнения. |
| `TEMPLATES` | `[]` | Список директорий с шаблонами Jinja2. |
| `STATIC_URL` | `"/static/"` | Префикс URL для статических файлов. |
| `STATIC_ROOT` | `None` | Путь к директории со статическими файлами. |

---

## Безопасность и Cookies

| Параметр | По умолчанию | Описание |
|---|---|---|
| `SESSION_COOKIE_SECURE` | `False` | Если `True`, cookie сессии передаются исключительно по защищенному протоколу HTTPS. |
| `SESSION_COOKIE_HTTPONLY` | `True` | Запрещает доступ к сессионной cookie через JavaScript (защита от XSS). |
| `SESSION_COOKIE_SAMESITE` | `"Lax"` | Политика SameSite для сессионных cookies (`"Lax"`, `"Strict"` или `"None"`). |
| `CSRF_COOKIE_SECURE` | `False` | Если `True`, cookie CSRF передаются только по HTTPS. |
| `CSRF_COOKIE_HTTPONLY` | `False` | Значение `False` позволяет JavaScript считывать CSRF-токен для AJAX-запросов. |
| `CSRF_COOKIE_SAMESITE` | `"Lax"` | Политика SameSite для cookies CSRF. |
| `SECURE_CONTENT_TYPE_NOSNIFF` | `True` | Устанавливает заголовок `X-Content-Type-Options: nosniff`. |
| `SECURE_FRAME_OPTIONS` | `"DENY"` | Заголовок `X-Frame-Options` (`"DENY"` или `"SAMEORIGIN"`). |
| `SECURE_REFERRER_POLICY` | `"same-origin"` | Управляет заголовком `Referrer-Policy`. |

---

## CORS и сжатие данных

| Параметр | По умолчанию | Описание |
|---|---|---|
| `CORS_ALLOWED_ORIGINS` | `[]` | Разрешенные источники для кросс-доменных запросов (`['*']` или конкретные домены). |
| `CORS_ALLOWED_CREDENTIALS` | `False` | Разрешение передачи авторизационных данных и cookies в кросс-доменных запросах. |
| `GZIP_MIN_LENGTH` | `200` | Минимальный размер тела ответа в байтах для активации сжатия GZip. |

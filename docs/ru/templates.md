# Шаблоны и статические файлы (Templates & Static)

Routly использует шаблонизатор Jinja2 для серверного рендеринга HTML и библиотеку WhiteNoise для эффективной раздачи статических файлов.

---

## Настройка шаблонизатора

Укажите пути к директориям шаблонов в `settings.py`:

```python
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

TEMPLATES = [
    {
        "DIRS": [BASE_DIR / "templates"],
    }
]
```

---

## Рендеринг шаблонов

Для отображения страницы вызовите метод `app.template()`:

```python
@app.get("/")
def home(request: Request):
    context = {"username": "Abdulbosit", "title": "Главная"}
    return app.template("index.html", context)
```

---

## Встроенные функции шаблонов

Routly автоматически добавляет полезные хелперы в окружение Jinja2:

### `csrf_input()`

Формирует скрытый HTML-тег `<input>` с действующим CSRF-токеном:

```html
<form method="POST" action="/submit">
  {{ csrf_input() }}
  <input type="text" name="name" required />
  <button type="submit">Отправить</button>
</form>
```

Результат:

```html
<input type="hidden" name="csrf_token" value="..." />
```

### `csrf_token()`

Возвращает значение CSRF-токена в виде строки для использования в JavaScript и AJAX-запросах:

```html
<script>
  const token = "{{ csrf_token() }}";
</script>
```

### `static('path')`

Генерирует корректный путь к статическому ресурсу с учетом префикса `STATIC_URL`:

```html
<link rel="stylesheet" href="{{ static('css/style.css') }}" />
<img src="{{ static('images/logo.png') }}" alt="Логотип" />
```

---

## Статические файлы с WhiteNoise

Настройте параметры статики в файле конфигурации:

```python
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static"
```

При запуске WSGI Routly автоматически интегрирует WhiteNoise. Это гарантирует максимальную скорость отдачи CSS, JavaScript, шрифтов и медиафайлов с правильными заголовками кэширования и сжатием GZip/Brotli.

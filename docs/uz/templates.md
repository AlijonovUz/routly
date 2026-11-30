# Shablonlar va Statik Fayllar (Templates & Static)

Routly HTML shablonlarini render qilish uchun Jinja2 dvigatelini, statik fayllarni samarali yetkazish uchun esa WhiteNoise kutubxonasini o‘z ichiga olgan.

---

## Shablonlarni sozlash

`settings.py` faylida shablonlar papkasini ko‘rsating:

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

## Shablonni render qilish

Shablonlarni `app.template()` orqali chaqiring:

```python
@app.get("/")
def home(request: Request):
    context = {"username": "Abdulbosit", "title": "Bosh Sahifa"}
    return app.template("index.html", context)
```

---

## O‘rnatilgan Shablon Yordamchilari

Routly Jinja2 muhitiga bir nechta foydali yordamchi funksiyalarni avtomat qo‘shadi:

### `csrf_input()`

Faol CSRF tokeni joylashtirilgan yashirin HTML `<input>` tegini chiqaradi:

```html
<form method="POST" action="/submit">
  {{ csrf_input() }}
  <input type="text" name="name" required />
  <button type="submit">Yuborish</button>
</form>
```

Natija:

```html
<input type="hidden" name="csrf_token" value="..." />
```

### `csrf_token()`

JavaScript AJAX so‘rovlarida ishlatish uchun toza CSRF token satrini qaytaradi:

```html
<script>
  const token = "{{ csrf_token() }}";
</script>
```

### `static('path')`

`STATIC_URL` bo‘yicha statik fayl yo‘lini to‘g‘ri shakllantiradi:

```html
<link rel="stylesheet" href="{{ static('css/style.css') }}" />
<img src="{{ static('images/logo.png') }}" alt="Logo" />
```

---

## WhiteNoise bilan Statik Fayllar

`settings.py` da statik fayllar parametrlarini sozlang:

```python
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static"
```

Routly WSGI ishga tushirish jarayonida ilovani WhiteNoise bilan avtomatik o‘rab oladi. Bu CSS, JavaScript, rasm va shriftlarni kesh sarlavhalari hamda GZip/Brotli siquvi bilan maksimal tezlikda yetkazib beradi.

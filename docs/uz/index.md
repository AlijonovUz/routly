# Routly ga xush kelibsiz!

**Routly** — bu yuqori unumdorlikka ega **Veb-ilovalar va REST API**lar yaratish uchun mo‘ljallangan zamonaviy, yengil va modulli Python mikrofreymvorki.

Standart WSGI asosida ortiqcha yuklarsiz qurilgan Routly toza marshrutlash (routing), avtomatik kontent kelishuvi (content negotiation), bank darajasidagi xavfsizlik va dasturchi uchun qulay interaktiv muhitni o‘zida mujassam etgan.

---

## Asosiy afzalliklari

- **Tezkor va qulay marshrutlash:** Aniq dekoratorlar (`@app.get`, `@app.post` va boshqalar) hamda dinamik URL parametrlari (`/users/{id}`).
- **Birinchi toifali REST API:** Python lug‘at (`dict`) va ro‘yxatlari (`list`) to‘g‘ridan-to‘g‘ri `application/json` formatiga o‘giriladi, shuningdek status kodli kortejlar (`return {"success": True}, 201`) qo‘llab-quvvatlanadi.
- **Tayyor Middleware tizimi:** CSRF, Clickjacking, MIME sniffing, Host header hujumlaridan himoya, imzolangan cookie sessiyalari va tezkor GZip siqish.
- **Tailwind CSS qorong‘u rejimdagi Debugger:** Xatolik yuz berganda barcha ma'lumotlar, request sarlavhalari va tracebackni bir marta bosish bilan nusxalash imkoniyati.
- **Jinja2 shablonlari va WhiteNoise:** Shablon merosxo‘rligi, xavfsizlik yordamchilari (`csrf_input`) va yuqori tezlikdagi statik fayllar yetkazib berish.
- **To‘liq WSGI standartiga mos:** Gunicorn, uWSGI, Waitress yoki istalgan WSGI serverda to‘g‘ridan-to‘g‘ri ishlaydi.

---

## O‘rnatish

Routly PyPI tizimida ochiq manbali paket sifatida mavjud. Uni `pip` orqali o‘rnating:

```bash
pip install routly
```

Ishlab chiqish va testlash paketlari bilan birga o‘rnatish:

```bash
pip install "routly[dev]"
```

---

## Tezkor boshlash (Quickstart)

`main.py` faylini yarating:

```python
from routly import RoutlyApp, Request

app = RoutlyApp()

@app.get("/")
def home(request: Request) -> str:
    return "<h1>Routly ga xush kelibsiz!</h1>"

@app.get("/hello/{name}")
def greet(request: Request, name: str) -> str:
    return f"Salom, {name}!"

@app.get("/api/items")
def list_items(request: Request) -> list:
    return [
        {"id": 1, "title": "Routly o'rganish", "done": True},
        {"id": 2, "title": "REST API yaratish", "done": False},
    ]

@app.post("/api/items")
def create_item(request: Request) -> tuple:
    payload = request.json or {}
    return {"status": "created", "item": payload}, 201

if __name__ == "__main__":
    from wsgiref.simple_server import make_server

    print("Server ishga tushdi: http://127.0.0.1:8000")
    with make_server("127.0.0.1", 8000, app) as server:
        server.serve_forever()
```

Serverni ishga tushiring:

```bash
python main.py
```

Brauzerda `http://127.0.0.1:8000` manzilini oching yoki `curl` orqali API ni sinab ko‘ring:

```bash
curl http://127.0.0.1:8000/api/items
```

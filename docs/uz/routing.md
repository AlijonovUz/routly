# Marshrutlash va Viewlar (Routing & Views)

Routly kiruvchi HTTP so‘rovlarini (request) tahlil qilib, ularni mos view funksiyalariga yetkazib beruvchi qulay routing tizimini taqdim etadi.

---

## HTTP dekoratorlari

Marshrutlarni ro‘yxatdan o‘tkazishning asosiy usuli `RoutlyApp` ob'ekti dekoratorlaridan foydalanishdir:

```python
from routly import RoutlyApp, Request

app = RoutlyApp()

@app.get("/users")
def get_users(request: Request):
    return "Foydalanuvchilar ro'yxati"

@app.post("/users")
def create_user(request: Request):
    return "Foydalanuvchi yaratish"

@app.put("/users/{id}")
def update_user(request: Request, id: str):
    return f"{id}-foydalanuvchini yangilash"

@app.patch("/users/{id}")
def partial_update_user(request: Request, id: str):
    return f"{id}-foydalanuvchini qisman yangilash"

@app.delete("/users/{id}")
def delete_user(request: Request, id: str):
    return f"{id}-foydalanuvchini o'chirish"
```

### Ko‘p metodli marshrutlar

Bir nechta HTTP metodlarini bitta funksiyada qayta ishlash uchun umumiy `@app.route` dekoratoridan foydalanishingiz mumkin:

```python
@app.route("/profile", methods=["GET", "POST"])
def profile(request: Request):
    if request.method == "POST":
        return "Profil saqlandi"
    return "Profilni ko'rish"
```

---

## Dinamik URL parametrlari

URL yo‘lidagi jingalak qavs `{param_nomi}` ichidagi parametrlar avtomatik ajratib olinadi va funksiyaga argument sifatida uzatiladi:

```python
@app.get("/posts/{slug}")
def show_post(request: Request, slug: str):
    return f"Maqola ko'rilmoqda: {slug}"

@app.get("/categories/{category_id}/items/{item_id}")
def show_item(request: Request, category_id: str, item_id: str):
    return f"Kategoriya: {category_id}, Mahsulot: {item_id}"
```

---

## Request (So‘rov) ob'ekti

Har bir view funksiyasi birinchi argument sifatida `request` ob'ektini qabul qiladi (WebOb'ning `Request` sinfiga asoslangan):

- `request.method`: Katta harflardagi HTTP metodi (`GET`, `POST`, `PUT` va h.k.).
- `request.path`: So‘rov yuborilgan URL yo‘li (masalan, `/api/items`).
- `request.GET`: URL parametrlariga kirish (`?page=2`).
- `request.POST`: Forma orqali yuborilgan ma'lumotlar.
- `request.json`: So‘rov tanasidan (body) o‘qib olingan JSON ma'lumot.
- `request.cookies`: Mijoz yuborgan cookie'lar.
- `request.session`: Shifrlangan va himoyalangan sessiya ma'lumotlari (`SessionMiddleware` yoqilganda).
- `request.csrf_token`: Faol CSRF tokeni (`CsrfMiddleware` yoqilganda).

---

## Qayta yo‘naltirish (Redirect)

Boshqa URL manziliga yo‘naltirish uchun `redirect` funksiyasidan foydalaning:

```python
from routly import redirect

@app.get("/eski-manzil")
def old_page(request: Request):
    return redirect("/yangi-manzil", status_code=301)
```

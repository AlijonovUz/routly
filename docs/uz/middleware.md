# Middleware va Xavfsizlik

Routly qatlamli (onion) middleware konveyeridan foydalanadi. Kiruvchi so‘rovlar (request) har bir middleware orqali yuqoridan pastga, javoblar (response) esa pastdan yuqoriga qaytib o‘tadi.

---

## Middleware sozlash

Middleware'larni `settings.py` faylida yoqish va tartibini belgilash mumkin:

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

## O‘rnatilgan Middleware'lar

### 1. SecurityMiddleware

Ilovani keng tarqalgan veb-hujumlardan himoya qiladi:
- **Host Header tekshiruvi:** `ALLOWED_HOSTS` ro‘yxati orqali soxta Host sarlavhalari bilan qilinadigan hujumlarni to‘xtatadi.
- **X-Frame-Options:** Saytni boshqa saytlar ichida `<iframe>` orqali ochishga yo‘l qo‘ymaydi (Clickjacking himoyasi).
- **X-Content-Type-Options:** `nosniff` rejimini yoqib, MIME turini soxtalashtirish xavfini bartaraf etadi.
- **Referrer-Policy:** Referer sarlavhasi uchinchi tomonlarga qanday uzatilishini boshqaradi.

### 2. CsrfMiddleware

Veb-formalarni Cross-Site Request Forgery (CSRF) hujumlaridan himoya qiladi (Double Submit Cookie mexanizmi):
- Xavfsiz CSRF token yaratadi va uni cookie'ga joylaydi (`routly_csrf`).
- O‘zgartiruvchi metodlar (`POST`, `PUT`, `PATCH`, `DELETE`) kelganda tokenni avtomatik tekshiradi.
- Tokenni HTML forma ichida (`csrf_token`) yoki maxsus sarlavha (`X-CSRFToken`) orqali yuborish mumkin.

### 3. SessionMiddleware

Mijoz tomonidagi cookie'larni HMAC-SHA256 yordamida kriptografik imzolab, buzilmas sessiya boshqaruvini taqdim etadi:
- `request.session` orqali to‘g‘ridan-to‘g‘ri lug‘at kabi ishlatiladi.
- `request.session` ga kiritilgan o‘zgarishlar `SECRET_KEY` bilan imzolanib, javob bilan birga cookie sifatida yuboriladi.
- Sessiyani tozalash (`request.session.clear()`) cookie'ni ham avtomatik o‘chiradi.

```python
@app.get("/login")
def login(request: Request):
    request.session["user_id"] = 42
    return "Tizimga kirildi"

@app.get("/profile")
def profile(request: Request):
    user_id = request.session.get("user_id")
    return f"Foydalanuvchi ID: {user_id}"
```

### 4. CorsMiddleware

Boshqa domenlarda ishlovchi frontendlar (React, Vue, mobil ilovalar) uchun CORS ruxsatlarini boshqaradi:
- `OPTIONS` preflight so‘rovlarini ushlab, ruxsat etilgan metod va sarlavhalarni qaytaradi.
- Ruxsat etilgan domenlar (`CORS_ALLOWED_ORIGINS`), cookie ruxsati (`CORS_ALLOWED_CREDENTIALS`) va `Vary: Origin` sarlavhasini qo‘llab-quvvatlaydi.

### 5. GZipMiddleware

`Accept-Encoding: gzip` qo‘llab-quvvatlovchi mijozlar uchun javob tanasini avtomatik siqib uzatadi:
- Faqatgina hajmi `GZIP_MIN_LENGTH` dan (standart 200 bayt) oshgan javoblarni siqadi.

### 6. ProcessTimeMiddleware

So‘rovning bajarilish vaqtini yuqori aniqlikda o‘lchab, javob sarlavhalariga `X-Process-Time` qiymatini biriktiradi.

---

## Shaxsiy Middleware yaratish

`BaseMiddleware` sinfidan voris olib, o‘z middleware'ingizni yaratishingiz mumkin:

```python
from routly.middleware.base import BaseMiddleware
from routly import Request, Response
from typing import Optional

class CustomHeaderMiddleware(BaseMiddleware):
    def process_request(self, request: Request) -> Optional[Response]:
        # Javob qaytarsangiz so'rov shu yerda to'xtaydi, None qaytarsangiz davom etadi
        return None

    def process_response(self, request: Request, response: Response) -> Response:
        response.headers["X-Powered-By"] = "Routly"
        return response
```

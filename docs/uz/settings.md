# Sozlamalar Ma'lumotnomasi (Settings Reference)

Routly sozlamalarni loyihaning asosiy papkasidagi `settings.py` faylidan yoki `ROUTLY_SETTINGS_MODULE` muhit o‘zgaruvchisida ko‘rsatilgan moduldan avtomatik yuklaydi.

---

## Asosiy Sozlamalar

| Sozlama | Standart qiymat | Tavsifi |
|---|---|---|
| `DEBUG` | `False` | Xatolik yuz berganda to‘liq traceback ekranini ko‘rsatadi. Production rejimida doimo `False` bo‘lishi shart! |
| `SECRET_KEY` | `""` | Sessiyalarni imzolash va CSRF tokenlar xavfsizligini ta'minlash uchun maxfiy kalit. |
| `ALLOWED_HOSTS` | `[]` | Host header hujumlaridan himoyalanish uchun ruxsat etilgan domenlar ro‘yxati (masalan, `['mysite.uz', '127.0.0.1']`). |
| `MIDDLEWARE` | `[...]` | Middleware sinflarining to‘liq yo‘llari ro‘yxati. |
| `TEMPLATES` | `[]` | Jinja2 shablonlar papkalari ro‘yxati. |
| `STATIC_URL` | `"/static/"` | Statik fayllar uchun URL prefiksi. |
| `STATIC_ROOT` | `None` | Statik fayllar saqlanadigan papka yo‘li. |

---

## Xavfsizlik va Cookie Sozlamalari

| Sozlama | Standart qiymat | Tavsifi |
|---|---|---|
| `SESSION_COOKIE_SECURE` | `False` | `True` qilinsa, sessiya cookie'lari faqat shifrlangan HTTPS orqali yuboriladi. |
| `SESSION_COOKIE_HTTPONLY` | `True` | JavaScript orqali cookie'ga kirishni taqiqlaydi (XSS hujumidan himoya). |
| `SESSION_COOKIE_SAMESITE` | `"Lax"` | Sessiya cookie'larining SameSite siyosati (`"Lax"`, `"Strict"` yoki `"None"`). |
| `CSRF_COOKIE_SECURE` | `False` | `True` qilinsa, CSRF cookie'lari faqat HTTPS orqali yuboriladi. |
| `CSRF_COOKIE_HTTPONLY` | `False` | AJAX so‘rovlarida JavaScript tokenni o‘qiy olishi uchun `False` turadi. |
| `CSRF_COOKIE_SAMESITE` | `"Lax"` | CSRF cookie'larining SameSite siyosati. |
| `SECURE_CONTENT_TYPE_NOSNIFF` | `True` | Brauzerga `X-Content-Type-Options: nosniff` sarlavhasini yuboradi. |
| `SECURE_FRAME_OPTIONS` | `"DENY"` | `X-Frame-Options` sarlavhasi (`"DENY"` yoki `"SAMEORIGIN"`). |
| `SECURE_REFERRER_POLICY` | `"same-origin"` | `Referrer-Policy` sarlavhasini boshqaradi. |

---

## CORS va Siqish Sozlamalari

| Sozlama | Standart qiymat | Tavsifi |
|---|---|---|
| `CORS_ALLOWED_ORIGINS` | `[]` | So‘rov yuborishiga ruxsat etilgan begona domenlar ro‘yxati (`['*']` yoki aniq domenlar). |
| `CORS_ALLOWED_CREDENTIALS` | `False` | Begona domen so‘rovlarida cookie va auth ma'lumotlariga ruxsat berish. |
| `GZIP_MIN_LENGTH` | `200` | Javob tanasi baytlarda ushbu hajmdan oshganda GZip siqish yoqiladi. |

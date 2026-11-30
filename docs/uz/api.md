# REST API Yaratish

Routly yordamida zamonaviy REST API yaratish juda sodda va qulay. Freymvork avtomatik JSON serializatsiya, status kodlar va tayyor xatoliklar tizimiga ega.

---

## Avtomatik JSON serializatsiya

View funksiyasi Python `dict` yoki `list` qaytarsa, Routly uni avtomatik JSON formatiga o‘tkazadi va `Content-Type: application/json` sarlavhasini biriktiradi:

```python
@app.get("/api/products")
def get_products(request: Request) -> list:
    return [
        {"id": 101, "nomi": "Noutbuk", "narxi": 999.99},
        {"id": 102, "nomi": "Sichqoncha", "narxi": 29.99},
    ]
```

---

## Maxsus status kodlarini qaytarish

Javob bilan birga maxsus HTTP status kodini qaytarish uchun `(ma'lumot, status_kodi)` ko‘rinishidagi kortej (tuple) qaytaring:

```python
@app.post("/api/products")
def create_product(request: Request) -> tuple:
    payload = request.json or {}
    new_product = {"id": 103, **payload}
    return new_product, 201
```

Shuningdek, uchinchi element sifatida sarlavhalarni ham berish mumkin: `(ma'lumot, status_kodi, sarlavhalar)`.

---

## HTTP Xatoliklari (Exceptions) va Abort

Routly `routly.exceptions` modulida standart HTTP istisnolari to‘plamini taqdim etadi:

```python
from routly.exceptions import BadRequest, Unauthorized, Forbidden, NotFound, abort

@app.get("/api/products/{id}")
def get_product(request: Request, id: str):
    if not id.isdigit():
        raise BadRequest("Mahsulot ID si faqat raqam bo'lishi kerak.")

    if id != "101":
        raise NotFound("Mahsulot topilmadi.")

    return {"id": int(id), "nomi": "Noutbuk"}
```

Yoki `abort` yordamchi funksiyasidan foydalanishingiz mumkin:

```python
@app.delete("/api/products/{id}")
def delete_product(request: Request, id: str):
    if not request.session.get("is_admin"):
        abort(403, "Administrator huquqi talab qilinadi.")
    return {"deleted": True}
```

### Mavjud xatoliklar jadvali

| Istisno (Exception) | Status Kodi | Tavsifi |
|---|---|---|
| `BadRequest` | 400 | Noto‘g‘ri ma'lumot yoki parametr sintaksisi |
| `Unauthorized` | 401 | Autentifikatsiya ma'lumotlari mavjud emas |
| `Forbidden` | 403 | Ruxsat yetarli emas |
| `NotFound` | 404 | So‘ralgan resurs mavjud emas |
| `MethodNotAllowed` | 405 | Ushbu marshrut uchun ruxsat berilmagan HTTP metod |
| `InternalServerError` | 500 | Kutilmagan server xatoligi |

---

## Kontent kelishuvi (Content Negotiation)

Xatolik yuz berganda:
- Agar mijoz `Accept: application/json` yuborgan bo‘lsa yoki `/api/...` marshrutiga so‘rov berilgan bo‘lsa, Routly tartibli JSON javobini qaytaradi:
  ```json
  {
    "error": {
      "code": 404,
      "message": "Mahsulot topilmadi."
    }
  }
  ```
- Agar mijoz brauzer bo‘lsa va `DEBUG = True` holatida bo‘lsa, Routly qorong‘u rejimdagi chiroyli interaktiv xatoliklar panelini (debugger) ko‘rsatadi.

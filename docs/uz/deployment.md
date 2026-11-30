# Serverga Joylash (Deployment & Production)

Routly 100% WSGI (Web Server Gateway Interface / PEP 3333) standartiga to‘liq mos keladi. Ilovangizni har qanday zamonaviy WSGI serverida ishga tushirishingiz mumkin.

---

## Production uchun Tekshiruv Ro‘yxati

Ilovani jonli serverga chiqarishdan oldin:

1. **Debug rejimini o‘chirish:** `settings.py` da `DEBUG = False` qilib belgilang.
2. **Kuchsiz kalitlarni almashtirish:** `SECRET_KEY` uchun tasodifiy, uzun va murakkab kalit o‘rnating.
3. **Domenlarni belgilash:** `ALLOWED_HOSTS = ["sizningdomen.uz", "www.sizningdomen.uz"]`.
4. **HTTPS cookie'larni yoqish:** SSL sertifikat ulanganda quyidagilarni `True` qiling:
   ```python
   SESSION_COOKIE_SECURE = True
   CSRF_COOKIE_SECURE = True
   ```

---

## Gunicorn bilan ishga tushirish

Linux muhitida production uchun [Gunicorn](https://gunicorn.org/) eng qulay va sinovdan o‘tgan server hisoblanadi.

Gunicorn'ni o‘rnating:

```bash
pip install gunicorn
```

Worker jarayonlari bilan ishga tushirish:

```bash
gunicorn -w 4 -b 127.0.0.1:8000 main:app
```

Bu yerda `main` — sizning `main.py` faylingiz, `app` — `RoutlyApp` nusxasi.

---

## Systemd Xizmatini Sozlash

Serverda avtomatik qayta ishga tushishini ta'minlash uchun `/etc/systemd/system/routly.service` faylini yarating:

```ini
[Unit]
Description=Routly Application Service
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/routly
Environment="PATH=/var/www/routly/.venv/bin"
ExecStart=/var/www/routly/.venv/bin/gunicorn -w 4 -b 127.0.0.1:8000 main:app
Restart=always

[Install]
WantedBy=multi-user.target
```

Xizmatni faollashtiring va yoqing:

```bash
sudo systemctl daemon-reload
sudo systemctl enable routly
sudo systemctl start routly
```

---

## Nginx Reverse Proxy Sozlamasi

Nginx konfiguratsiyasini `/etc/nginx/sites-available/routly` faylida yarating:

```nginx
server {
    listen 80;
    server_name sizningdomen.uz;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Konfiguratsiyani ulang va Nginx'ni qayta yuklang:

```bash
sudo ln -s /etc/nginx/sites-available/routly /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

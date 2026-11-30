# Развертывание в продакшене (Deployment)

Routly на 100% соответствует стандарту WSGI (PEP 3333). Приложения на базе Routly можно запускать на любых проверенных WSGI-серверах.

---

## Чеклист перед развертыванием

Перед выпуском приложения в боевой режим:

1. **Отключите режим отладки:** Убедитесь, что `DEBUG = False`.
2. **Смените секретный ключ:** Установите надежную псевдослучайную строку высокой энтропии в `SECRET_KEY`.
3. **Укажите разрешенные хосты:** Задайте `ALLOWED_HOSTS = ["yourdomain.com", "www.yourdomain.com"]`.
4. **Активируйте защиту cookie для HTTPS:**
   ```python
   SESSION_COOKIE_SECURE = True
   CSRF_COOKIE_SECURE = True
   ```

---

## Запуск с помощью Gunicorn

[Gunicorn](https://gunicorn.org/) является стандартом де-факто для развертывания WSGI-приложений в Linux.

Установите Gunicorn:

```bash
pip install gunicorn
```

Запуск с пулом воркеров:

```bash
gunicorn -w 4 -b 127.0.0.1:8000 main:app
```

Здесь `main` — имя вашего файла `main.py`, а `app` — экземпляр класса `RoutlyApp`.

---

## Настройка системной службы Systemd

Для автозапуска и контроля процесса создайте файл `/etc/systemd/system/routly.service`:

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

Активируйте службу:

```bash
sudo systemctl daemon-reload
sudo systemctl enable routly
sudo systemctl start routly
```

---

## Настройка обратного прокси Nginx

Создайте конфигурацию виртуального хоста `/etc/nginx/sites-available/routly`:

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Активируйте конфигурацию и перезагрузите Nginx:

```bash
sudo ln -s /etc/nginx/sites-available/routly /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

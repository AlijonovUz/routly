Deployment & Production
=======================

Routly adheres 100% to the WSGI (Web Server Gateway Interface) standard (PEP 3333). You can deploy your Routly applications on any production WSGI server.

Production Checklist
--------------------

Before deploying your application:

1. **Disable Debug Mode:** Set ``DEBUG = False`` in your ``settings.py`` or environment.
2. **Generate a Strong Secret Key:** Set a random, high-entropy string for ``SECRET_KEY``.
3. **Configure Allowed Hosts:** Set ``ALLOWED_HOSTS = ["yourdomain.com", "www.yourdomain.com"]``.
4. **Enable Secure Cookies:** When serving over HTTPS/SSL:

   .. code-block:: python

      SESSION_COOKIE_SECURE = True
      CSRF_COOKIE_SECURE = True

Running with Gunicorn
---------------------

`Gunicorn <https://gunicorn.org/>`_ is the recommended WSGI HTTP server for production deployments on Linux.

Install Gunicorn:

.. code-block:: bash

   pip install gunicorn

Start the application with worker processes:

.. code-block:: bash

   gunicorn -w 4 -b 127.0.0.1:8000 main:app

Where ``main`` refers to your ``main.py`` module and ``app`` refers to the ``RoutlyApp`` instance.

Systemd Service Configuration
-----------------------------

Create a systemd service file at ``/etc/systemd/system/routly.service``:

.. code-block:: ini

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

Enable and start the service:

.. code-block:: bash

   sudo systemctl daemon-reload
   sudo systemctl enable routly
   sudo systemctl start routly

Nginx Reverse Proxy Configuration
---------------------------------

Configure Nginx as a reverse proxy in ``/etc/nginx/sites-available/routly``:

.. code-block:: nginx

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

Enable the configuration and reload Nginx:

.. code-block:: bash

   sudo ln -s /etc/nginx/sites-available/routly /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl reload nginx

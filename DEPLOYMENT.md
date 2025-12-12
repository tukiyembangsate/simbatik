# Deployment Guide - SIMBATIK

This comprehensive guide covers deploying the SIMBATIK application to Production Environments.

## 📁 1. Module Structure
The deployment module prepares the app for auto-detection by hosting platforms.
```
simbatik/
├── Procfile                # Heroku/Railway/Render auto-detect file
├── wsgi.py                 # WSGI Entry point
├── gunicorn.conf.py        # Gunicorn server configuration
├── requirements.txt        # Production dependencies
├── app/
│   └── production_config.py # Secure production settings
└── deployment/
    └── simbatik.service    # Systemd service for VPS (Ubuntu/Debian)
```

## 🚀 2. Quick Deploy (PaaS)
Supported Platforms: **Railway, Heroku, Render, DigitalOcean App Platform**

1. **Push to Git**: Ensure all files are committed.
2. **Connect Repository**: Link your GitHub/GitLab repo to the platform.
3. **Configuration**: Set these Environment Variables in the platform dashboard:
   - `SECRET_KEY`: (Generate a strong random string)
   - `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`: (Your Database Credentials)
   - `APP_ENV`: `production` (Optional, defaults to production in wsgi.py)
   
   **Note**: The platform will automatically detect `Procfile` and `requirements.txt`.

## 🖥️ 3. VPS Deployment (Ubuntu/Debian)

### A. Environment Setup
```bash
# 1. Update & Install Dependencies
sudo apt update
sudo apt install python3-pip python3-venv mysql-server nginx git

# 2. Clone Project
cd /var/www
sudo git clone <your-repo-url> simbatik
cd simbatik

# 3. Permissions
sudo chown -R www-data:www-data /var/www/simbatik
sudo chmod -R 775 /var/www/simbatik/app/static/images/uploads
```

### B. Python Setup
```bash
# Switch to user (optional but verified permissions)
sudo -u www-data bash

# Create Virtual Env
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create .env file
cp .env.example .env
nano .env  # Edit with production credentials
```

### C. Systemd Service
This ensures the app runs in the background and restarts on failure.
```bash
# 1. Copy Service File
sudo cp deployment/simbatik.service /etc/systemd/system/

# 2. Start & Enable
sudo systemctl daemon-reload
sudo systemctl start simbatik
sudo systemctl enable simbatik

# 3. Check Status
sudo systemctl status simbatik
```

### D. Nginx Reverse Proxy
Create `/etc/nginx/sites-available/simbatik`:
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /static {
        alias /var/www/simbatik/app/static;
    }
}
```
Link and restart Nginx:
```bash
sudo ln -s /etc/nginx/sites-available/simbatik /etc/nginx/sites-enabled
sudo systemctl restart nginx
```

## 🛠️ 4. Windows Hosting (Waitress)
If hosting on Windows Server:
1. Install **Waitress**: `pip install waitress`
2. Create `run_waitress.py`:
   ```python
   from waitress import serve
   from wsgi import application
   serve(application, host='0.0.0.0', port=8000)
   ```
3. Run: `python run_waitress.py`

## ❓ Troubleshooting
- **Logs**: `journalctl -u simbatik` (VPS) or Platform Logs (PaaS).
- **Database**: Ensure `flask db upgrade` is run after deployment.

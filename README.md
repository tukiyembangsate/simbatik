# SIMBATIK - Portal Sekolah

Portal informasi sekolah modern dengan sistem manajemen Batik Asmen menggunakan Flask, MySQL, dan Tailwind CSS.

## Fitur Utama

### Portal Publik
- **Landing Page Modern**: Hero section dengan animasi AOS, statistik, dan CTA
- **Informasi Program**: Nama, latar belakang, dan tujuan program
- **Fasilitas**: Showcase fasilitas dengan foto dan deskripsi
- **Statistik Siswa**: Grafik interaktif jumlah siswa per tahun
- **Profil Pengajar**: Grid pengajar dengan foto dan kompetensi
- **Timeline Perkembangan**: Dokumentasi perkembangan program
- **Informasi ANBK**: Hasil dan persiapan ANBK 2024/2025
- **Dashboard Pengunjung**: Statistik dan informasi publik

### Dashboard Admin
- **Manajemen Program**: CRUD informasi program
- **Manajemen Fasilitas**: CRUD fasilitas dengan upload gambar
- **Manajemen Siswa**: CRUD data siswa peserta Batik Asmen
- **Manajemen Pengajar**: CRUD profil pengajar dengan foto
- **Manajemen Dokumentasi**: Upload dan kelola foto/dokumen
- **Manajemen ANBK**: CRUD laporan ANBK
- **Kontrol Akses**: Sistem autentikasi admin

## Teknologi

- **Backend**: Flask (Python)
- **Database**: MySQL
- **Template Engine**: Jinja2
- **Frontend**: HTML5, CSS3, Tailwind CSS
- **Animasi**: AOS.js
- **Charts**: Chart.js
- **Icons**: Font Awesome

## Instalasi

### 1. Clone Repository
```bash
cd /media/tukiyembgsate/Data\ Negara/Project\ Programming/simbatik
```

### 2. Buat Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# atau
venv\Scripts\activate  # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Konfigurasi Database
Buat file `.env` dari `.env.example`:
```bash
cp .env.example .env
```

Edit `.env` dan sesuaikan konfigurasi database:
```
DB_HOST=localhost
DB_PORT=3306
DB_NAME=simbatik_db
DB_USER=root
DB_PASSWORD=your_password
SECRET_KEY=your-secret-key-here
```

### 5. Buat Database MySQL
```bash
mysql -u root -p
```
```sql
CREATE DATABASE simbatik_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```

### 6. Inisialisasi Database
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 7. Buat User Admin (Opsional)
Buka Python shell:
```bash
python
```
```python
from app import create_app, db
from app.models.user import User

app = create_app()
with app.app_context():
    admin = User(username='admin', email='admin@sekolah.sch.id')
    admin.set_password('admin123')
    db.session.add(admin)
    db.session.commit()
    print("Admin user created!")
```

### 8. Jalankan Aplikasi
```bash
python run.py
```

Aplikasi akan berjalan di `http://localhost:5000`

## Struktur Project

```
simbatik/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── config.py            # Konfigurasi
│   ├── models/              # Database models
│   ├── routes/              # Route handlers
│   ├── templates/           # Jinja2 templates
│   ├── static/              # CSS, JS, images
│   └── utils/               # Helper functions
├── migrations/              # Database migrations
├── requirements.txt         # Python dependencies
├── run.py                   # Entry point
└── .env                     # Environment variables
```

## Penggunaan

### Akses Publik
- **Beranda**: `/`
- **Program**: `/program`
- **Latar Belakang**: `/background`
- **Tujuan**: `/objectives`
- **Fasilitas**: `/facilities`
- **Output**: `/outputs`
- **Dashboard Pengunjung**: `/visitor/dashboard`

### Admin
- **Login**: `/auth/login`
- **Dashboard Admin**: `/admin/dashboard`
- **Kelola Program**: `/admin/program`
- **Kelola Fasilitas**: `/admin/facilities`
- **Kelola Siswa**: `/admin/students`
- **Kelola Pengajar**: `/admin/teachers`
- **Kelola Dokumentasi**: `/admin/documentation`
- **Kelola ANBK**: `/admin/anbk`

## Kredensial Default

Setelah membuat user admin:
- **Username**: admin
- **Password**: admin123

**PENTING**: Ubah password default setelah login pertama!

## Fitur Keamanan

- Password hashing menggunakan Werkzeug
- Session management dengan Flask-Login
- CSRF protection dengan Flask-WTF
- File upload validation
- SQL injection protection dengan SQLAlchemy ORM

## Deployment

Untuk production:
1. Set `FLASK_ENV=production` di `.env`
2. Gunakan web server seperti Gunicorn
3. Setup reverse proxy dengan Nginx
4. Aktifkan HTTPS
5. Gunakan database production yang aman

## Lisensi

© 2024 SIMBATIK. All rights reserved.

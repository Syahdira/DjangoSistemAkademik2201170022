import os
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-*h79tkx36)26dbqq7j%j-*&#ux+99kdx8m(7%&86!e601m3(k('

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

# Izinkan semua host agar bisa diakses via IP Laptop maupun Ngrok
ALLOWED_HOSTS = ['*']

# Konfigurasi CSRF untuk alamat Ngrok Anda
CSRF_TRUSTED_ORIGINS = [
    'https://unwinnable-rememberingly-suzette.ngrok-free.dev',
]

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'mahasiswa', 
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'project1.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.media',
            ],
        },
    },
]

WSGI_APPLICATION = 'project1.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Internationalization
LANGUAGE_CODE = 'id-id'
TIME_ZONE = 'Asia/Jakarta'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]

# ==========================================
# 1. KONFIGURASI MEDIA (FOTO PROFIL)
# ==========================================
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# ==========================================
# 2. KONFIGURASI EMAIL (SUMATERA BARAT UPGRISBA)
# ==========================================
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'sumaterabaratuniversitaspgri@gmail.com' 
EMAIL_HOST_PASSWORD = 'dilvnoyjqyteifpn' 

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ==========================================
# 3. KONFIGURASI LOGIN REDIRECT
# ==========================================
# Jika user mencoba akses halaman terproteksi tanpa login, lempar ke sini:
LOGIN_URL = 'login'

# Setelah login berhasil:
LOGIN_REDIRECT_URL = 'dashboard'

# PERHATIAN: LOGOUT_REDIRECT_URL sengaja dikosongkan/dihapus agar 
# logika logout ditangani secara dinamis di views.py (Admin vs Mahasiswa)

# ==========================================
# 4. SETTING NGROK & SECURITY PROXY
# ==========================================
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
USE_X_FORWARDED_HOST = True
USE_X_FORWARDED_PORT = True
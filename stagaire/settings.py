from pathlib import Path
import os, sys

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-stagaire-iscae-2026'
DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.staticfiles',
    'django.contrib.messages',
    # apps – ordre important (utilisateur contient les templatetags)
    'utilisateur',
    'encadreur',
    'etudiant',
    'stage',
    'entreprise',
    'soutenance',
    'jury',
    'audit_log',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'stagaire.urls'

TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [BASE_DIR / 'templates'],
    'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.debug',
        'django.template.context_processors.request',
        'django.contrib.messages.context_processors.messages',
    ]},
}]

WSGI_APPLICATION = 'stagaire.wsgi.application'

# ── Oracle (oracledb thin driver – pas besoin d'Oracle Client) ─────────────────
import oracledb
oracledb.version = "8.3.0"
sys.modules["cx_Oracle"] = oracledb

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.oracle',
        'NAME': 'localhost:1521/XEPDB1',  
        'USER': 'system',                   
        'PASSWORD': 'admin',          
    }
}

# ── Sessions base de données (table Django) ────────────────────────────────────
SESSION_ENGINE = 'django.contrib.sessions.backends.db'
SESSION_COOKIE_AGE = 28800   # 8h

# ── Messages storage en cookie (pas besoin de table Django) ───────────────────
MESSAGE_STORAGE = 'django.contrib.messages.storage.cookie.CookieStorage'

# ── Fichiers statiques ────────────────────────────────────────────────────────
STATIC_URL  = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ── Chemin utils.py accessible depuis n'importe quelle app ───────────────────
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import os
import re
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

# ===== Segurança =====
SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY não definida. Copie .env.example para .env e preencha.")

DEBUG = os.environ.get("DEBUG", "False") == "True"

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")
    if host.strip()
]

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",")
    if origin.strip()
]

# Configurações de HTTPS e Proxy em Produção (DEBUG=False)
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = os.environ.get("SECURE_SSL_REDIRECT", "False") == "True"
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True

# Endereço do painel administrativo (configurável pelo .env)
ADMIN_URL = os.environ.get("ADMIN_URL", "gestao/")

# ===== Dados da loja (White-Label via .env) =====
SITE_NAME = os.getenv("SITE_NAME", "Recife Motors")
SITE_SHORT_NAME = os.getenv("SITE_SHORT_NAME", "RM")
SITE_SUBTITLE = os.getenv("SITE_SUBTITLE", "Seminovos & Novos")
SITE_LOGO_URL = os.getenv("SITE_LOGO_URL", "")
WHATSAPP_NUMBER = os.getenv("WHATSAPP_NUMBER", "")


def _valid_hex_color(value: str, fallback: str) -> str:
    cleaned = (value or "").strip()
    return cleaned if re.match(r"^#[0-9a-fA-F]{6}$", cleaned) else fallback


BRAND_ACCENT = _valid_hex_color(os.getenv("BRAND_ACCENT", ""), "#f97316")
BRAND_ACCENT_HOVER = _valid_hex_color(os.getenv("BRAND_ACCENT_HOVER", ""), "#ea580c")
SITE_CITY = os.getenv("SITE_CITY", "Recife, PE")
HOURS_WEEKDAYS = os.getenv("HOURS_WEEKDAYS", "Seg a Sex: 08h às 18h")
HOURS_SATURDAY = os.getenv("HOURS_SATURDAY", "Sábado: 08h às 13h")
DEVELOPER_CREDIT = os.getenv("DEVELOPER_CREDIT", "Plataforma desenvolvida por Diego Souza Tech")

# ===== Aplicações =====
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "whitenoise.runserver_nostatic",
    "django.contrib.staticfiles",
    "core",
    "vehicles",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.site_info",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# ===== Banco de dados (SQLite local por padrão; DATABASE_URL se configurado) =====
DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
    )
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ===== Idioma e fuso horário =====
LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Recife"
USE_I18N = True
USE_TZ = True
USE_THOUSAND_SEPARATOR = True

# ===== Arquivos estáticos (WhiteNoise) e mídia local =====
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
"""
Django settings for the Cavin Otieno Medical Clinic project.

Configuration strategy
----------------------
The cloud configuration is the active path. Every value that differs between a
local run and a deployed run is read from the environment, so the same code
runs unchanged on a developer machine and on Railway or Render.

Each local-specific variant is kept directly underneath its cloud counterpart
as a commented block. To restore a local run, uncomment that block.

Environment variables
---------------------
DJANGO_SECRET_KEY            Secret key used to sign cookies and tokens.
DJANGO_DEBUG                 "True" or "False". Defaults to False in the cloud.
DJANGO_ALLOWED_HOSTS         Comma separated host names the app answers for.
DJANGO_CSRF_TRUSTED_ORIGINS  Comma separated "https://host" entries.
DATABASE_URL                 Full database URL (PostgreSQL in the cloud).
SECURE_SSL_REDIRECT          "True" or "False". Defaults to True in the cloud.
EMAIL_BACKEND                "console" (default) or "smtp".
EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD, EMAIL_USE_TLS
AWS_STORAGE_BUCKET_NAME      Enables S3 compatible media storage when set.
"""

import logging
import os
import sys
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent


# --------------------------------------------------------------------------
# Environment helpers
# --------------------------------------------------------------------------
def env_flag(name, default=False):
    """Read a boolean environment variable."""
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def env_list(name, default=None):
    """Read a comma separated environment variable as a list."""
    raw = os.environ.get(name)
    if not raw:
        return list(default or [])
    return [item.strip() for item in raw.split(",") if item.strip()]


# Cloud platforms export their own identifiers, which lets the same settings
# module detect a deployed run without any extra configuration.
RAILWAY_ENVIRONMENT = os.environ.get("RAILWAY_ENVIRONMENT", "")
RENDER_SERVICE_NAME = os.environ.get("RENDER_SERVICE_NAME", "")
IS_CLOUD = bool(RAILWAY_ENVIRONMENT or RENDER_SERVICE_NAME or os.environ.get("DYNO"))

# Local development variant: set DJANGO_DEBUG=True and DJANGO_ALLOWED_HOSTS to
# "localhost,127.0.0.1" when running against the local XAMPP MariaDB instance.
DEBUG = env_flag("DJANGO_DEBUG", default=not IS_CLOUD)


# --------------------------------------------------------------------------
# Security
# --------------------------------------------------------------------------
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-local-development-key-change-me-before-deploying",
)

# The placeholder keys are published in the repository, so they must never
# sign the cookies and tokens of a live site.
PLACEHOLDER_SECRET_KEYS = {
    "django-insecure-local-development-key-change-me-before-deploying",
    "build-time-placeholder-replaced-at-runtime",
}

# The cloud always requires a real key. A container can opt in with
# DJANGO_REQUIRE_SECRET_KEY, while a local run stays convenient.
REQUIRE_SECRET_KEY = env_flag("DJANGO_REQUIRE_SECRET_KEY", default=IS_CLOUD)

if REQUIRE_SECRET_KEY and SECRET_KEY in PLACEHOLDER_SECRET_KEYS:
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY must be set to a unique random value before the "
        "site is served. Generate one with: python -c \"import secrets; "
        "print(secrets.token_urlsafe(48))\""
    )


def default_allowed_hosts():
    """Derive the host list from the platform when it is not set explicitly."""
    hosts = []
    railway_domain = os.environ.get("RAILWAY_PUBLIC_DOMAIN")
    if railway_domain:
        hosts.append(railway_domain)
    render_host = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
    if render_host:
        hosts.append(render_host)
    if not hosts:
        # Local development variant: uncomment to pin the local hosts.
        hosts.extend(["localhost", "127.0.0.1", "[::1]"])
    return hosts


ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", default=default_allowed_hosts())

if IS_CLOUD and not ALLOWED_HOSTS:
    # Without a discovered domain the app would reject every request, so fall
    # back to accepting any host and log the recommendation to pin it down.
    ALLOWED_HOSTS = ["*"]

CSRF_TRUSTED_ORIGINS = env_list(
    "DJANGO_CSRF_TRUSTED_ORIGINS",
    default=[f"https://{host}" for host in ALLOWED_HOSTS if host not in ("*",)],
)


# --------------------------------------------------------------------------
# Applications and middleware
# --------------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "whitenoise.runserver_nostatic",
    "medical",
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

ROOT_URLCONF = "clinicproject.urls"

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
                "medical.context_processors.site_context",
            ],
        },
    },
]

WSGI_APPLICATION = "clinicproject.wsgi.application"
ASGI_APPLICATION = "clinicproject.asgi.application"


# --------------------------------------------------------------------------
# Database
# --------------------------------------------------------------------------
# The cloud path uses DATABASE_URL, which Railway and Render populate with the
# PostgreSQL connection string for the linked database.
#
# Local development variant: uncomment the SQLite block and comment out the
# DATABASE_URL block to run without a database server.
#
# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.sqlite3",
#         "NAME": BASE_DIR / "db.sqlite3",
#     }
# }

DATABASE_URL = os.environ.get("DATABASE_URL", "")

if DATABASE_URL:
    DATABASES = {"default": dj_database_url.parse(DATABASE_URL, conn_max_age=600)}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# --------------------------------------------------------------------------
# Internationalisation
# --------------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Nairobi"
USE_I18N = True
USE_TZ = True


# --------------------------------------------------------------------------
# Static and media files
# --------------------------------------------------------------------------
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

def static_storage_backend():
    """Choose the backend that serves the collected static files.

    The manifest storage gives every file a hashed name, which lets the
    browser cache it for a year. It needs the static files to have been
    collected first, so when the manifest is missing the plain storage is
    used instead. Without this the site would answer every request with an
    error when the collectstatic step was skipped.
    """
    if (STATIC_ROOT / "staticfiles.json").exists():
        return "whitenoise.storage.CompressedManifestStaticFilesStorage"

    logging.getLogger(__name__).warning(
        "No static files manifest at %s. Run collectstatic before serving the "
        "site, otherwise the assets are served without hashed names.",
        STATIC_ROOT,
    )
    return "whitenoise.storage.CompressedStaticFilesStorage"


STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": static_storage_backend()},
}

if DEBUG or "test" in sys.argv:
    # A development run and the test runner serve the files straight from
    # the source directory, so nothing has to be collected first.
    STORAGES["staticfiles"]["BACKEND"] = (
        "django.contrib.staticfiles.storage.StaticFilesStorage"
    )
elif "collectstatic" in sys.argv:
    # The collectstatic step is what creates the manifest in the first place,
    # so it always uses the manifest storage even when none exists yet.
    STORAGES["staticfiles"]["BACKEND"] = (
        "whitenoise.storage.CompressedManifestStaticFilesStorage"
    )

# Object storage for uploaded documents and patient photos. Railway and Render
# provide an ephemeral filesystem, so anything written to MEDIA_ROOT is lost on
# the next deploy. Set AWS_STORAGE_BUCKET_NAME to keep uploads in an S3
# compatible bucket instead.
#
# Local development variant: leave AWS_STORAGE_BUCKET_NAME unset so uploads
# are written to MEDIA_ROOT on the local disk.
AWS_STORAGE_BUCKET_NAME = os.environ.get("AWS_STORAGE_BUCKET_NAME", "")

if AWS_STORAGE_BUCKET_NAME:
    STORAGES["default"] = {"BACKEND": "storages.backends.s3boto3.S3Boto3Storage"}
    AWS_ACCESS_KEY_ID = os.environ.get("AWS_ACCESS_KEY_ID", "")
    AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY", "")
    AWS_STORAGE_REGION_NAME = os.environ.get("AWS_STORAGE_REGION_NAME", "")
    AWS_S3_ENDPOINT_URL = os.environ.get("AWS_S3_ENDPOINT_URL", "") or None
    AWS_DEFAULT_ACL = None
    AWS_QUERYSTRING_AUTH = False
    AWS_S3_FILE_OVERWRITE = False

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# --------------------------------------------------------------------------
# Email
# --------------------------------------------------------------------------
# Email delivery.
#
# A local run prints the messages to the application log, which keeps the
# site working without a mailbox.
#
# In the cloud the messages are discarded when no mailbox is configured, so
# that a booking request never waits for a mail server and the clinical
# details of a request are never written to the application log. Set
# EMAIL_BACKEND to smtp and provide the credentials to deliver them.
EMAIL_BACKEND = os.environ.get("EMAIL_BACKEND", "")

if not EMAIL_BACKEND:
    if IS_CLOUD:
        EMAIL_BACKEND = "clinicproject.mail.NullEmailBackend"
    else:
        EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

def is_smtp_backend(backend):
    """Whether the given email backend delivers over SMTP.

    Django names the class EmailBackend in the smtp module, so the check has
    to match the module path and not the class name alone.
    """
    return backend.endswith("smtp.EmailBackend")


if is_smtp_backend(EMAIL_BACKEND):
    EMAIL_HOST = os.environ.get("EMAIL_HOST", "smtp.gmail.com")
    EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
    EMAIL_USE_TLS = env_flag("EMAIL_USE_TLS", default=True)
    EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
    EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
    # A bounded timeout keeps a slow or unreachable mail server from holding
    # up the booking request.
    EMAIL_TIMEOUT = int(os.environ.get("EMAIL_TIMEOUT", "10"))

DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "noreply@cavinotienoclinic.co.ke")


# --------------------------------------------------------------------------
# Site metadata and contact details
# --------------------------------------------------------------------------
SITE_NAME = "Cavin Otieno Medical Clinic"
SITE_TAGLINE = "Professional Healthcare Services in Kenya"
SITE_DESCRIPTION = "Quality medical care by Cavin Otieno and team in Nairobi, Kenya."

CONTACT_PHONE = os.environ.get("CONTACT_PHONE", "+254708101604")
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "cavin.otieno012@gmail.com")
WHATSAPP_NUMBER = os.environ.get("WHATSAPP_NUMBER", "254708101604")
CLINIC_ADDRESS = os.environ.get("CLINIC_ADDRESS", "Nairobi, Kenya")


# --------------------------------------------------------------------------
# Security middleware options
# --------------------------------------------------------------------------
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "same-origin"

# Cloud platforms terminate TLS at the proxy, so Django has to trust the
# forwarded protocol header to issue HTTPS redirects and secure cookies.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

SECURE_SSL_REDIRECT = env_flag("SECURE_SSL_REDIRECT", default=IS_CLOUD)
SECURE_HSTS_SECONDS = int(
    os.environ.get("SECURE_HSTS_SECONDS", "0" if not IS_CLOUD else "31536000")
)
SECURE_HSTS_INCLUDE_SUBDOMAINS = env_flag(
    "SECURE_HSTS_INCLUDE_SUBDOMAINS", default=IS_CLOUD
)
SECURE_HSTS_PRELOAD = env_flag("SECURE_HSTS_PRELOAD", default=IS_CLOUD)

# The secure cookie flags follow the HTTPS setting rather than the debug flag.
# When the site is served over HTTPS the cookies are secure only, which stops
# them from travelling over an unencrypted connection. When HTTPS is off, for
# example in a local run of the production configuration, the cookies stay
# usable over plain HTTP. Set DJANGO_SECURE_COOKIES to override the decision.
SECURE_COOKIES = env_flag("DJANGO_SECURE_COOKIES", default=SECURE_SSL_REDIRECT)

SESSION_COOKIE_SECURE = SECURE_COOKIES
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SECURE = SECURE_COOKIES
CSRF_COOKIE_SAMESITE = "Lax"

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "cavin-otieno-clinic",
    }
}


# --------------------------------------------------------------------------
# Global error handlers
# --------------------------------------------------------------------------
handler404 = "clinicproject.views.handler404"
handler500 = "clinicproject.views.handler500"

# --------------------------------------------------------------------------
# Logging
# --------------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {"format": "[{asctime}] {levelname} {name}: {message}", "style": "{"},
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "standard",
        },
    },
    "root": {"handlers": ["console"], "level": os.environ.get("DJANGO_LOG_LEVEL", "INFO")},
}

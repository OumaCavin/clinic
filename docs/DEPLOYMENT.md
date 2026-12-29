# Deployment guide

The application is a standard Django project, so it deploys to any platform
that can run a Python process. Two configurations are provided at the
repository root: **Railway** as the primary target and **Render** as the
documented fallback. A container image is included for platforms that need
one.

## What each file does

| File | Read by | Purpose |
| --- | --- | --- |
| `Procfile` | Railway, Heroku style platforms | Declares the `web` process and the one off `release` migration step |
| `build.sh` | Railway, Render build stage | Installs dependencies and collects static files. Render runs it and then applies the migrations |
| `runtime.txt` | Railway, Render | Pins the Python version |
| `.python-version` | Railway, Render | The same pin in the format both platforms read natively |
| `railway.json` | Railway | Builder, start command, restart policy and health check path |
| `render.yaml` | Render | Blueprint with the web service, the environment variables and PostgreSQL |
| `Dockerfile` | Any container platform | Container image running gunicorn |
| `.dockerignore` | Docker | Keeps the build context small |

## Railway, the primary target

**Cost.** The Railway Free plan is $0 per month and includes $5 of usage
credit each month with no credit card required. A service gets 1 vCPU and
0.5 GB of RAM, one 0.5 GB volume and one PostgreSQL database in the same
project. Services sleep after a few minutes without traffic and wake on the
next request. The Hobby plan is $5 per month for an always on service.

**Steps**

1. Create a project on [railway.app](https://railway.app) and add the
   `OumaCavin/clinic` repository.
2. Railway reads `railway.json` and the `Procfile`. The build command is
   `bash build.sh`.
3. Add a PostgreSQL database and link it to the service. Railway sets
   `DATABASE_URL` automatically.
4. Set the environment variables:

   | Variable | Value |
   | --- | --- |
   | `DJANGO_SECRET_KEY` | A long random string, for example the output of `openssl rand -base64 48` |
   | `DJANGO_ALLOWED_HOSTS` | The generated domain, for example `clinic-production.up.railway.app` |
   | `DJANGO_CSRF_TRUSTED_ORIGINS` | `https://clinic-production.up.railway.app` |
   | `DJANGO_DEBUG` | `False` |

   `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` are derived from
   the platform environment automatically, so they only need to be set when a
   custom domain is added.
5. Deploy. The `release` process type runs `python manage.py migrate` once,
   then the `web` process starts gunicorn.
6. Check `https://<your-domain>/health/`. It returns the service status and
   the database status as JSON.

## Render, the fallback

**Cost.** The Render free web service includes 750 instance hours per month
and spins down after 15 idle minutes, with roughly a minute to wake up. Free
PostgreSQL has a 1 GB limit and expires 30 days after creation. A paid web
service starts at $7 per month with 512 MB of RAM and 0.5 of a CPU.

**Steps**

1. Choose **New and then Blueprint** on [render.com](https://render.com) and
   point it at this repository.
2. `render.yaml` creates the web service, the PostgreSQL database and the
   environment variables. `DJANGO_SECRET_KEY` is generated automatically.
3. Fill in `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` with the
   service domain.
4. Apply the blueprint. The build command installs dependencies, collects the
   static files and applies the migrations.
5. Check `https://<your-service>.onrender.com/health/`.

## Python version

The project targets Python 3.12. The version is pinned in `runtime.txt`
(`python-3.12`) and in `.python-version` (`3.12`), and `render.yaml` sets
`PYTHON_VERSION` to the same minor release. A minor level pin keeps every
platform on the latest security patched 3.12 release instead of failing on a
patch release the platform has already retired.

## Environment variables

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `DJANGO_SECRET_KEY` | yes in production | insecure development key | Signs cookies, sessions and tokens |
| `DJANGO_DEBUG` | no | `False` in the cloud | Never set this to `True` in production |
| `DJANGO_ALLOWED_HOSTS` | no | derived from the platform | Hosts the application answers for |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | no | derived from the hosts | Origins allowed to POST |
| `DATABASE_URL` | no | SQLite | PostgreSQL connection string |
| `SECURE_SSL_REDIRECT` | no | `True` in the cloud | Redirect HTTP to HTTPS |
| `DJANGO_SECURE_COOKIES` | no | follows `SECURE_SSL_REDIRECT` | Marks the session and CSRF cookies as HTTPS only |
| `SECURE_HSTS_SECONDS` | no | one year in the cloud | Strict Transport Security |
| `SECURE_HSTS_INCLUDE_SUBDOMAINS` | no | `True` in the cloud | Apply HSTS to every subdomain |
| `SECURE_HSTS_PRELOAD` | no | `True` in the cloud | Allow the browser preload list |
| `EMAIL_BACKEND` | no | `console` locally, discarded in the cloud | `console` prints to the log, `smtp` sends mail |
| `EMAIL_HOST` | with smtp | `smtp.gmail.com` | SMTP host |
| `EMAIL_PORT` | with smtp | `587` | SMTP port |
| `EMAIL_HOST_USER` | with smtp | empty | SMTP user |
| `EMAIL_HOST_PASSWORD` | with smtp | empty | SMTP password or app password |
| `AWS_STORAGE_BUCKET_NAME` | no | empty | Enables S3 compatible upload storage |
| `AWS_ACCESS_KEY_ID` | with a bucket | empty | Bucket access key |
| `AWS_SECRET_ACCESS_KEY` | with a bucket | empty | Bucket secret key |
| `AWS_STORAGE_REGION_NAME` | with a bucket | empty | Bucket region |
| `AWS_S3_ENDPOINT_URL` | no | empty | Custom endpoint for a compatible provider |
| `CONTACT_PHONE` | no | `+254708101604` | Clinic line shown across the site |
| `CONTACT_EMAIL` | no | `cavin.otieno012@gmail.com` | Clinic mailbox |
| `WHATSAPP_NUMBER` | no | `254708101604` | Number in international format, without the plus sign |

## Storage

The bundled site imagery lives in `media/images` and is committed to the
repository, so it is present on every deploy.

Anything uploaded through the admin panel is different. Railway and Render
provide an ephemeral filesystem, so a file written to the media directory is
lost the next time the service is rebuilt.

Two options:

1. **Object storage, recommended.** Set `AWS_STORAGE_BUCKET_NAME` and the
   credentials. Uploads are written to the bucket and the application serves
   them from there. The bucket works with AWS S3, Cloudflare R2, MinIO and
   other compatible providers.
2. **A persistent volume.** Railway attaches a volume to the service, which
   survives a rebuild. The Free plan includes one 0.5 GB volume. This is the
   simpler option for a small clinic, but the volume cannot be shared between
   services and the free allowance is small.

## Reverting to a local setup

The cloud configuration is the active path in `clinicproject/settings.py`.
Each local specific variant sits directly underneath as a comment.

To run against a local XAMPP MariaDB instance, comment out the `DATABASE_URL`
block, uncomment the SQLite block below it and export the connection values:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "clinic_db",
        "USER": "root",
        "PASSWORD": "",
        "HOST": "localhost",
        "PORT": "3306",
        "OPTIONS": {
            "charset": "utf8mb4",
            "init_command": "SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci",
        },
    }
}
```

Then export the matching environment variables:

```bash
export DATABASE_URL=mysql://root:@localhost:3306/clinic_db
export DJANGO_DEBUG=True
export DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
export SECURE_SSL_REDIRECT=False
```

The MySQL driver is PyMySQL, which `clinicproject/__init__.py` registers as
MySQLdb when it is installed. Install it with
`pip install -r requirements_mysql_fallback.txt`.

XAMPP ships MariaDB 10.4 and Django 5.2 requires MariaDB 10.5 or newer, so
either install a newer MariaDB or use the SQLite fallback.

## Troubleshooting

**The page loads without styling.** The static files were not collected. Run
`python manage.py collectstatic --noinput` and confirm that
`STATICFILES_DIRS` points at a directory that exists.

**The form returns 403.** The CSRF token was rejected. Set
`DJANGO_CSRF_TRUSTED_ORIGINS` to the exact public origin, including the
scheme.

**Images return 404.** Object storage is not configured and the application is
serving the media directory. Check that `media/images` was deployed, or
configure the bucket.

**Every request returns 400.** The `Host` header is not in `ALLOWED_HOSTS`.
Set `DJANGO_ALLOWED_HOSTS` to the domain the service is reached on. The
container image accepts any host by default, so pin it when you deploy.

**The health endpoint returns 503.** The database is unreachable. Check
`DATABASE_URL` and that the database is attached to the service.

**The service sleeps on the free tier.** That is the expected behaviour of the
free plan. Use the Hobby plan for an always on service.

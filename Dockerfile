# Container image for the Cavin Otieno Medical Clinic website.
#
# Build:
#   docker build -t cavin-otieno-clinic .
# Run:
#   docker run -p 8000:8000 -e DJANGO_SECRET_KEY=<key> cavin-otieno-clinic
#
# DJANGO_ALLOWED_HOSTS defaults to every host so the container answers on any
# address it is reached on. Pin it to the real domain when you deploy:
#   -e DJANGO_ALLOWED_HOSTS="clinic.example.com"

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DJANGO_DEBUG=False \
    DJANGO_SECRET_KEY=build-time-placeholder-replaced-at-runtime \
    DJANGO_ALLOWED_HOSTS=*

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["gunicorn", "clinicproject.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120", "--access-logfile", "-", "--error-logfile", "-"]

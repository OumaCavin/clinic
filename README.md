<div align="center">

# Cavin Otieno Medical Clinic

### A production ready Django website for a modern medical practice in Nairobi, Kenya

[![Django](https://img.shields.io/badge/Django-5.2-092E20?style=flat-square&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=flat-square&logo=bootstrap&logoColor=white)](https://getbootstrap.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat-square&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Gunicorn](https://img.shields.io/badge/Gunicorn-27.0-499848?style=flat-square&logo=gunicorn&logoColor=white)](https://gunicorn.org/)
[![WhiteNoise](https://img.shields.io/badge/WhiteNoise-6.12-FFFFFF?style=flat-square&logo=python&logoColor=black)](https://whitenoise.readthedocs.io/)
[![Railway](https://img.shields.io/badge/Deploy-Railway-424242?style=flat-square&logo=railway&logoColor=white)](https://railway.app/)
[![Render](https://img.shields.io/badge/Deploy-Render-46E3B7?style=flat-square&logo=render&logoColor=white)](https://render.com/)
[![CI](https://github.com/OumaCavin/clinic/actions/workflows/ci.yml/badge.svg)](https://github.com/OumaCavin/clinic/actions/workflows/ci.yml)
[![GitHub Actions](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)](https://github.com/features/actions)
[![License](https://img.shields.io/badge/License-MIT-2C5F2D?style=flat-square)](LICENSE)

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.2-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new/template?template=https%3A%2F%2Fgithub.com%2FOumaCavin%2Fclinic)
[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

</div>

---

**Quality healthcare, delivered with care.** A fast, accessible and fully
server backed website for Dr. Cavin Otieno's medical clinic, covering general
consultations, preventive care, paediatric care, emergency services, chronic
disease management and laboratory diagnostics.

Patients can browse services, read about the doctor and the practice, request
an appointment and send a message. Every request is validated on the server
and stored in the database, so the clinic team can act on it from the Django
admin panel.

## Live deployment

| Environment | Platform | URL | Notes |
| --- | --- | --- | --- |
| Production | Railway | `https://<your-service>.up.railway.app` | Primary target, free tier with $5 of monthly usage credit |
| Fallback | Render | `https://<your-service>.onrender.com` | Free web service, spins down after 15 idle minutes |
| Local | Docker or gunicorn | `http://127.0.0.1:8000` | Reproduces the production pipeline exactly |

> The table above lists the deployment targets. Add the published URL in the
> table cell once the service is live, then the screenshots and diagrams below
> double as the demonstration of the running application.
> See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for the step by step release.

## Screenshots

Captured from the running application with a real browser, in production
mode, under gunicorn.

### Homepage

![Homepage desktop](docs/screenshots/home-desktop.jpg)

### Appointments with server side validation

![Appointments with validation errors](docs/screenshots/appointments-validation-desktop.jpg)

### Appointment confirmation

![Appointment confirmation](docs/screenshots/appointment-success-desktop.jpg)

### Contact and confirmation

| Contact page | Message received |
| --- | --- |
| ![Contact page](docs/screenshots/contact-desktop.jpg) | ![Contact confirmation](docs/screenshots/contact-success-desktop.jpg) |

### About and services

| About the clinic | Medical services |
| --- | --- |
| ![About page](docs/screenshots/about-desktop.jpg) | ![Services page](docs/screenshots/services-desktop.jpg) |

### Mobile

| Mobile homepage | Mobile booking |
| --- | --- |
| ![Mobile homepage](docs/screenshots/home-mobile.jpg) | ![Mobile appointments](docs/screenshots/appointments-mobile.jpg) |

| Mobile navigation | Error handling |
| --- | --- |
| ![Mobile navigation](docs/screenshots/home-mobile-menu.jpg) | ![404 page](docs/screenshots/404-desktop.jpg) |

## Features

**Patient facing**

- Five fully responsive pages: home, about, services, contact and appointments
- Server validated appointment booking that stores the request in the database
- Server validated contact form that stores the message for the clinic team
- Inline field errors, a confirmation page after every successful submission
- WhatsApp hand off as an alternative channel, with the phone number in the
  correct international format so the link actually resolves
- Emergency strip with the clinic line always visible
- Branded 404 and 500 pages, an XML sitemap and Open Graph metadata

**Staff facing**

- Django admin for departments, doctors, services, patients, appointments,
  medical records, prescriptions, test results and pages
- A dedicated appointment request queue with emergency and first visit flags
- An email notification to the patient and the clinic for every booking,
  delivered over SMTP when a mailbox is configured. Without one the booking
  still goes through and the operator is told the confirmation was not sent
- Reference data seeded by migration, so a fresh database is immediately usable

**Engineering**

- Environment driven configuration, identical code on a laptop and in the cloud
- PostgreSQL in production, SQLite as the local fallback
- WhiteNoise for hashed and compressed static assets
- Optional S3 compatible object storage for uploads
- 27 automated tests covering the pages, both forms and CSRF enforcement,
  plus a 27 step browser run that drives the real forms in Chromium
- GitHub Actions pipeline for checks and deployment

## Architecture

The full set of diagrams lives in [docs/diagrams](docs/diagrams) as pure
Mermaid source, which GitHub renders natively. The diagram index is in
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

### System architecture

```mermaid
flowchart TB
    Browser["Patient browser<br/>Mobile or desktop"]

    subgraph ThirdParty["Third party assets"]
        Bootstrap["Bootstrap 5.3<br/>CSS and JavaScript"]
        FontAwesome["Font Awesome 6.5<br/>Iconography"]
        GoogleFonts["Google Fonts<br/>Inter typeface"]
    end

    subgraph Application["Application service on Railway or Render"]
        Proxy["Edge proxy<br/>TLS termination, HTTPS redirect, HSTS"]
        Gunicorn["Gunicorn WSGI server<br/>2 to 3 workers on $PORT"]
        Middleware["Django middleware<br/>security, sessions, CSRF, messages"]
        Views["Django views and forms<br/>page rendering and validation"]
        Static["WhiteNoise<br/>hashed and compressed static files"]
    end

    subgraph Data["Data layer"]
        Database[("PostgreSQL 16<br/>requests, appointments, messages, records")]
        ObjectStore[("S3 compatible bucket<br/>patient photos and attachments")]
    end

    Staff["Clinic staff<br/>Django admin back office"]

    Browser -->|"HTTPS request"| Proxy
    Proxy --> Gunicorn
    Gunicorn --> Middleware
    Middleware --> Views
    Views --> Static
    Static -->|"CSS, JavaScript, favicon"| Browser
    Browser --> Bootstrap
    Browser --> FontAwesome
    Browser --> GoogleFonts
    Views -->|"ORM queries"| Database
    Views -->|"file uploads"| ObjectStore
    Staff -->|"HTTPS"| Proxy
```

> Source: [docs/diagrams/system-architecture.mmd](docs/diagrams/system-architecture.mmd)

### Request and data flow

```mermaid
sequenceDiagram
    autonumber
    actor Patient
    participant Browser
    participant Proxy as Platform proxy
    participant Gunicorn
    participant Django
    participant Middleware as Security middleware
    participant View as Django view
    participant Form as Django form
    participant ORM as Django ORM
    participant DB as PostgreSQL

    Patient->>Browser: Opens the appointments page
    Browser->>Proxy: GET /appointments/
    Proxy->>Gunicorn: Forward over the private network
    Gunicorn->>Django: WSGI request
    Django->>Middleware: Security, session, CSRF and auth checks
    Middleware->>View: Resolve the appointments view
    View->>Form: Build the unbound form
    Form-->>Browser: Rendered HTML with a CSRF token
    Browser-->>Patient: Booking form with client side validation

    Patient->>Browser: Fills in the form and submits
    Browser->>Proxy: POST /appointments/ with the CSRF token
    Proxy->>Gunicorn: Forward the request
    Gunicorn->>Django: WSGI request
    Django->>Middleware: Verify the CSRF token
    Middleware->>View: Dispatch to the view
    View->>Form: Validate the submitted data

    alt The form is valid
        Form-->>View: Cleaned data
        View->>ORM: Create the appointment request
        ORM->>DB: INSERT INTO medical_appointmentrequest
        DB-->>ORM: Stored row
        ORM-->>View: Saved record
        View-->>Browser: Redirect to the confirmation page
        Browser-->>Patient: Confirmation with the next steps
    else The form is invalid
        Form-->>View: Field errors
        View-->>Browser: Render the form with the error messages
        Browser-->>Patient: Errors shown next to each field
    end
```

> Source: [docs/diagrams/request-data-flow.mmd](docs/diagrams/request-data-flow.mmd)

### Deployment pipeline

```mermaid
flowchart LR
    Developer["Developer<br/>git push to main"]
    Repository["GitHub repository<br/>OumaCavin/clinic"]

    subgraph Actions["GitHub Actions"]
        Checks["Django check<br/>and check --deploy"]
        Tests["Test suite<br/>against PostgreSQL"]
        Static["Collect static files"]
        Guard["Secret scan<br/>blocks committed tokens"]
    end

    subgraph Platform["Deployment platform"]
        Railway["Railway service<br/>Nixpacks build"]
        Render["Render service<br/>Blueprint build"]
        Proc["Procfile<br/>gunicorn bound to $PORT"]
        Release["Release phase<br/>python manage.py migrate"]
        Health["Health endpoint<br/>/health/"]
    end

    Live["Live website"]

    Developer -->|"git push"| Repository
    Repository --> Actions
    Actions -->|"every check passes"| Railway
    Actions -->|"every check passes"| Render
    Railway --> Proc
    Render --> Proc
    Proc --> Release
    Release --> Health
    Health -->|"200 with the database status"| Live
    Actions -->|"a check fails"| Blocked["Deployment is blocked"]
```

> Source: [docs/diagrams/ci-cd-pipeline.mmd](docs/diagrams/ci-cd-pipeline.mmd)

### Data model

```mermaid
erDiagram
    DEPARTMENT ||--o{ DOCTOR : employs
    PATIENT ||--o{ APPOINTMENT : books
    DOCTOR ||--o{ APPOINTMENT : attends
    SERVICE ||--o{ APPOINTMENT : booked_as
    PATIENT ||--o{ MEDICAL_RECORD : has
    DOCTOR ||--o{ MEDICAL_RECORD : writes
    APPOINTMENT ||--o{ MEDICAL_RECORD : documents
    MEDICAL_RECORD ||--o{ PRESCRIPTION : results_in
    PATIENT ||--o{ PRESCRIPTION : receives
    DOCTOR ||--o{ PRESCRIPTION : issues
    PATIENT ||--o{ TEST_RESULT : has
    DOCTOR ||--o{ TEST_RESULT : orders
    PATIENT ||--o{ APPOINTMENT_REQUEST : submits
    APPOINTMENT_REQUEST o|--o| APPOINTMENT : becomes
    APPOINTMENT_REQUEST o|--o| PATIENT : "confirmed as"

    PATIENT {
        int id PK
        string first_name
        string last_name
        string phone
        string email
        date date_of_birth
        string gender
        text medical_history
        text allergies
        string insurance_provider
    }

    APPOINTMENT_REQUEST {
        int id PK
        string first_name
        string last_name
        string email
        string phone
        date preferred_date
        time preferred_time
        string service
        string status
        bool is_emergency
        bool is_first_visit
    }

    APPOINTMENT {
        int id PK
        date appointment_date
        time appointment_time
        time end_time
        string status
        string priority
        text reason_for_visit
    }

    CONTACT_MESSAGE {
        int id PK
        string name
        string email
        string phone
        string subject
        text message
        string status
    }
```

> Source: [docs/diagrams/data-model.mmd](docs/diagrams/data-model.mmd)

### Project structure

```mermaid
flowchart TB
    Root["clinic"]

    Root --> Config["clinicproject"]
    Root --> App["medical"]
    Root --> Tpl["templates"]
    Root --> Static["static"]
    Root --> Media["media"]
    Root --> Deploy["deployment files"]
    Root --> Github[".github"]

    Config --> Settings["settings.py"]
    Config --> ConfigUrls["urls.py"]
    Config --> ConfigWsgi["wsgi.py"]

    App --> AppModels["models.py"]
    App --> AppViews["views.py"]
    App --> AppForms["forms.py"]
    App --> AppServices["services.py"]
    App --> AppAdmin["admin.py"]
    App --> AppMigrations["migrations"]

    Tpl --> TplBase["base.html"]
    Tpl --> TplHome["home.html"]
    Tpl --> TplAbout["about.html"]
    Tpl --> TplServices["services.html"]
    Tpl --> TplContact["contact.html"]
    Tpl --> TplAppointments["appointments.html"]

    Static --> StaticCss["css/site.css"]
    Static --> StaticJs["js/site.js"]

    Deploy --> Procfile["Procfile"]
    Deploy --> BuildSh["build.sh"]
    Deploy --> RailwayJson["railway.json"]
    Deploy --> RenderYaml["render.yaml"]
    Deploy --> Dockerfile["Dockerfile"]

    Github --> Ci["workflows/ci.yml"]
    Github --> Cd["workflows/deploy.yml"]
```

> Source: [docs/diagrams/project-structure.mmd](docs/diagrams/project-structure.mmd)

## Technology stack

| Layer | Technology | Version | Purpose |
| --- | --- | --- | --- |
| Language | Python | 3.12 | Application language |
| Framework | Django | 5.2 | Web framework, ORM, admin, forms |
| Template engine | Django templates | 5.2 | Server rendered HTML with template inheritance |
| CSS framework | Bootstrap | 5.3 | Responsive grid and components |
| Icons | Font Awesome | 6.5 | Iconography |
| Typography | Google Fonts, Inter | latest | Typeface |
| Database | PostgreSQL | 16 | Production data store |
| Local database | SQLite | 3 | Development fallback |
| WSGI server | Gunicorn | 23 | Application server on Railway and Render |
| Static files | WhiteNoise | 6.7 | Hashed and compressed assets without a CDN |
| Object storage | django-storages and boto3 | latest | Optional S3 compatible upload storage |
| Container | Docker | 24+ | Alternative deployment path |
| CI and CD | GitHub Actions | latest | Checks, tests and deployment |
| Platform | Railway and Render | free tier | Hosting and managed PostgreSQL |

## Getting started

### Prerequisites

- Python 3.12
- pip or uv
- PostgreSQL for production, or nothing at all for the SQLite fallback

### Local setup

```bash
git clone https://github.com/OumaCavin/clinic.git
cd clinic

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser   # optional, for the admin panel
python manage.py runserver
```

Open `http://127.0.0.1:8000/` and the site is running. The migration seeds the
departments, the doctor and the service catalogue, so the admin panel and the
booking workflow work immediately.

To reproduce the production pipeline locally:

```bash
export DJANGO_DEBUG=False
export DJANGO_SECRET_KEY="a-long-random-value-for-the-local-run"
export DJANGO_ALLOWED_HOSTS="localhost,127.0.0.1"
export SECURE_SSL_REDIRECT=False

python manage.py collectstatic --noinput
gunicorn clinicproject.wsgi:application --bind 127.0.0.1:8000 --workers 2
```

### Local MariaDB with XAMPP

The project still supports a local XAMPP MariaDB instance. XAMPP ships
MariaDB 10.4, and Django 5.2 requires **MariaDB 10.5 or newer**, so either
install a newer MariaDB separately or use the SQLite fallback described above.
See [XAMPP_SETUP.md](XAMPP_SETUP.md) for the full walkthrough.

## Configuration

Every value that changes between environments is read from the environment.
Copy `.env.example` to `.env` as a starting point.

| Variable | Default | Purpose |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | insecure development key | Signs cookies and tokens, **must** be set in production |
| `DJANGO_DEBUG` | `False` in the cloud, `True` locally | Debug mode |
| `DJANGO_ALLOWED_HOSTS` | derived from the platform | Comma separated host names |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | derived from the hosts | Comma separated origins for POST requests |
| `DATABASE_URL` | empty | PostgreSQL connection string, empty means SQLite |
| `SECURE_SSL_REDIRECT` | `True` in the cloud | Redirect HTTP to HTTPS |
| `SECURE_HSTS_SECONDS` | one year in the cloud | Strict Transport Security lifetime |
| `EMAIL_BACKEND` | `console` | `console` or `smtp` |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | placeholders | SMTP credentials |
| `AWS_STORAGE_BUCKET_NAME` | empty | Enables S3 compatible media storage |
| `CONTACT_PHONE`, `CONTACT_EMAIL`, `WHATSAPP_NUMBER` | clinic defaults | Contact details shown across the site |

## Deployment

The deployment configuration lives at the repository root, which is where
Railway, Render and Docker look for it.

| File | Purpose |
| --- | --- |
| `Procfile` | The web process and the one off migration release step |
| `build.sh` | Dependency install and static collection |
| `runtime.txt` | Python version |
| `railway.json` | Railway builder, start command and health check |
| `render.yaml` | Render Blueprint with the web service and PostgreSQL |
| `Dockerfile` | Container image for any container platform |
| `.dockerignore` | Keeps the image lean |
| `docs/DEPLOYMENT.md` | The full platform walkthrough |

### Railway

1. Create a new project and add the GitHub repository `OumaCavin/clinic`.
2. Railway detects the `Procfile` and the `railway.json` automatically.
3. Add a PostgreSQL database and link it, which sets `DATABASE_URL`.
4. Set `DJANGO_SECRET_KEY` to a long random value.
5. Set `DJANGO_ALLOWED_HOSTS` to the generated domain, for example
   `clinic-production.up.railway.app`.
6. Deploy. The release step runs the migrations, then gunicorn serves the app.

The free plan gives $5 of usage credit each month, no credit card required,
and 1 vCPU with 0.5 GB of RAM per service.

### Render

1. Choose **New and then Blueprint**, and point it at this repository.
2. `render.yaml` creates the web service and the PostgreSQL database.
3. Fill in `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS`.
4. Apply the blueprint. The build command installs, collects static files and
   runs the migrations.

The free web service gives 750 instance hours per month, spins down after 15
idle minutes and the free PostgreSQL database expires after 30 days, so use it
as a fallback rather than the primary target.

### Docker

```bash
docker build -t cavin-otieno-clinic .
docker run -p 8000:8000 \
  -e DJANGO_SECRET_KEY="a-long-random-value" \
  -e DJANGO_ALLOWED_HOSTS="your-domain.example" \
  -e DATABASE_URL="postgresql://user:password@host:5432/clinic" \
  cavin-otieno-clinic
```

The image accepts any host by default so the container answers on whichever
address it is reached on. Pin `DJANGO_ALLOWED_HOSTS` to the real domain when
you deploy it.

### Object storage for uploads

Railway and Render provide an ephemeral filesystem, so anything written to the
media directory is lost on the next deploy. Set `AWS_STORAGE_BUCKET_NAME`
together with the bucket credentials to store uploads in an S3 compatible
bucket instead. Without it the application serves the media directory itself,
which is fine for the bundled site imagery but not for patient uploads.

## Continuous integration and delivery

The pipeline is defined in `.github/workflows`.

**`ci.yml` runs on every push and pull request**

- Django system check and deployment check
- The test suite against a real PostgreSQL service
- Static file collection
- A secret scan that fails the build if a GitHub token is ever committed

**`deploy.yml` runs on every push to `main`**

- Deploys to Railway when `RAILWAY_TOKEN` and `RAILWAY_SERVICE` are set
- Deploys to Render when `RENDER_API_KEY` and `RENDER_SERVICE_ID` are set
- Polls the health endpoint until the new release reports healthy

Add the following repository secrets to activate the deployment jobs:

| Secret | Purpose |
| --- | --- |
| `RAILWAY_TOKEN` | Railway API token |
| `RAILWAY_SERVICE` | Railway service identifier |
| `RAILWAY_ENVIRONMENT` | Railway environment, usually `production` |
| `RENDER_API_KEY` | Render API key |
| `RENDER_SERVICE_ID` | Render service identifier |
| `HEALTHCHECK_URL` | Public health endpoint used for verification |

## Testing

```bash
python manage.py test medical --verbosity 2
```

The suite covers every public page, the sitemap, the health endpoint, the 404
handler, both forms with valid and invalid input, the past date and future
date of birth rules, phone number validation and CSRF enforcement.

The browser suite runs against a live server:

```bash
bash build.sh
DJANGO_DEBUG=False DJANGO_SECRET_KEY="a-local-value" \
  DJANGO_ALLOWED_HOSTS="localhost,127.0.0.1" SECURE_SSL_REDIRECT=False \
  gunicorn clinicproject.wsgi:application --bind 127.0.0.1:8000 --workers 2 &

python scripts/e2e_smoke_test.py
```

The end to end browser suite that produced the screenshots lives in
`scripts/e2e_smoke_test.py`. It drives Chromium against a running gunicorn
server, exercises both forms and captures the gallery.

## Contributing

Commit messages follow the conventional format `<type>(<scope>): <description>`:

```bash
git config user.name "OumaCavin"
git config user.email "cavin.otieno012@gmail.com"

git commit -m "feat(appointments): store booking requests in the database"
git commit -m "fix(contact): correct the WhatsApp link format"
git commit -m "docs(readme): add the deployment walkthrough"
```

Allowed types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`,
`build`, `ci` and `chore`. See [GIT_INSTRUCTIONS.md](GIT_INSTRUCTIONS.md) for
the full rules.

## Contact

**Dr. Cavin Otieno**
Cavin Otieno Medical Clinic, Nairobi, Kenya

- Phone: [+254708101604](tel:+254708101604)
- WhatsApp: [wa.me/254708101604](https://wa.me/254708101604)
- Email: [cavin.otieno012@gmail.com](mailto:cavin.otieno012@gmail.com)
- LinkedIn: [cavin-otieno-9a841260](https://www.linkedin.com/in/cavin-otieno-9a841260/)

## Author

Built and maintained by **Cavin Otieno** (`OumaCavin`).

## License

MIT. See the [LICENSE](LICENSE) file for the full text.

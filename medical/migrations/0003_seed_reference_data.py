"""Seed the reference data used by the public website.

The site is deployed with an empty database, so the departments, the doctor
and the service catalogue are inserted here to make the admin panel and the
appointment workflow usable straight after the first migration.
"""

from django.db import migrations

DEPARTMENTS = [
    {
        "name": "General Practice",
        "description": "Primary care, general consultations and family medicine.",
        "head_doctor": "Dr. Cavin Otieno",
    },
    {
        "name": "Emergency Medicine",
        "description": "Round the clock emergency assessment and stabilisation.",
        "head_doctor": "Dr. Cavin Otieno",
    },
    {
        "name": "Preventive Care",
        "description": "Health screening, immunisation and wellness programmes.",
        "head_doctor": "Dr. Cavin Otieno",
    },
    {
        "name": "Laboratory Services",
        "description": "Diagnostic testing and laboratory investigations.",
        "head_doctor": "Laboratory Team",
    },
]

DOCTORS = [
    {
        "first_name": "Cavin",
        "last_name": "Otieno",
        "phone": "+254708101604",
        "email": "cavin.otieno012@gmail.com",
        "license_number": "GM-KE-2014-0001",
        "specialization": "general",
        "department": "General Practice",
        "experience_years": 12,
        "bio": (
            "Board-certified family medicine practitioner with over ten years of "
            "experience providing quality healthcare services to the Kenyan "
            "community, covering general consultations, preventive care and "
            "emergency medicine."
        ),
        "consultation_fee": "2500.00",
        "available_days": "Mon,Tue,Wed,Thu,Fri,Sat",
        "available_time_start": "08:00",
        "available_time_end": "17:30",
    },
]

SERVICES = [
    {
        "name": "General Consultation",
        "category": "consultation",
        "description": "A full clinical review with the doctor, including history, examination and a management plan.",
        "duration_minutes": 30,
        "price": "2500.00",
        "preparation_instructions": "Bring any previous medical records and a list of current medication.",
    },
    {
        "name": "Preventive Care & Screening",
        "category": "preventive",
        "description": "Routine health screening covering blood pressure, blood sugar, weight and cardiovascular risk.",
        "duration_minutes": 45,
        "price": "1500.00",
        "preparation_instructions": "Fast for eight hours before the appointment and bring your insurance card.",
    },
    {
        "name": "Pediatric Care",
        "category": "consultation",
        "description": "Assessment and treatment for infants, children and adolescents, including immunisation reviews.",
        "duration_minutes": 30,
        "price": "2500.00",
        "preparation_instructions": "Bring the child's immunization record and any previous growth charts.",
    },
    {
        "name": "Emergency Services",
        "category": "emergency",
        "description": "Round the clock emergency assessment, stabilisation and referral when required.",
        "duration_minutes": 60,
        "price": "3000.00",
        "preparation_instructions": "Call ahead on +254708101604 so the team can prepare for your arrival.",
    },
    {
        "name": "Chronic Disease Management",
        "category": "treatment",
        "description": "Ongoing review and adjustment of treatment for diabetes, hypertension and related conditions.",
        "duration_minutes": 30,
        "price": "2000.00",
        "preparation_instructions": "Bring your monitoring device and a record of recent readings.",
    },
    {
        "name": "Laboratory & Diagnostic Services",
        "category": "laboratory",
        "description": "Diagnostic testing for blood counts, chemistry, cultures and other investigations.",
        "duration_minutes": 30,
        "price": "1200.00",
        "preparation_instructions": "Some tests require fasting. Confirm with the clinic before your visit.",
    },
]


def seed_reference_data(apps, schema_editor):
    """Insert the departments, doctor and service catalogue."""
    Department = apps.get_model("medical", "Department")
    Doctor = apps.get_model("medical", "Doctor")
    Service = apps.get_model("medical", "Service")

    departments = {}
    for payload in DEPARTMENTS:
        department, _ = Department.objects.get_or_create(
            name=payload["name"], defaults=payload
        )
        departments[payload["name"]] = department

    for payload in DOCTORS:
        defaults = dict(payload)
        department_name = defaults.pop("department")
        defaults["department"] = departments[department_name]
        Doctor.objects.get_or_create(
            license_number=payload["license_number"], defaults=defaults
        )

    for payload in SERVICES:
        Service.objects.get_or_create(name=payload["name"], defaults=payload)


def remove_reference_data(apps, schema_editor):
    """Remove the seeded rows again."""
    Department = apps.get_model("medical", "Department")
    Doctor = apps.get_model("medical", "Doctor")
    Service = apps.get_model("medical", "Service")

    Doctor.objects.filter(license_number__in=[d["license_number"] for d in DOCTORS]).delete()
    Service.objects.filter(name__in=[s["name"] for s in SERVICES]).delete()
    Department.objects.filter(name__in=[d["name"] for d in DEPARTMENTS]).delete()


class Migration(migrations.Migration):
    """Seed reference data for the clinic website."""

    dependencies = [
        ("medical", "0002_alter_medicalrecord_record_date_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_reference_data, remove_reference_data),
    ]

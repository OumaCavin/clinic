"""
Views for the public clinic website.
"""

import logging

from django.db import connection
from django.http import JsonResponse
from django.shortcuts import redirect, render

from medical.forms import AppointmentRequestForm, ContactMessageForm
from medical.models import ContactMessage
from medical.services import (
    create_appointment_request,
    save_contact_message,
)

logger = logging.getLogger(__name__)


def home(request):
    """Home page view."""
    context = {
        "title": "Home",
        "hero_title": "Professional Healthcare Services in Kenya",
        "hero_subtitle": "Quality medical care by Cavin Otieno and team",
    }
    return render(request, "home.html", context)


def about(request):
    """About page view."""
    context = {
        "title": "About Us",
        "about_title": "Meet Dr. Cavin Otieno",
        "about_content": (
            "Dr. Cavin Otieno is a dedicated medical professional with years of experience "
            "in providing quality healthcare services in Kenya. Our clinic is committed to "
            "delivering personalized, compassionate care to every patient who walks through "
            "our doors.\n\nWith a focus on modern medical practices and patient-centered "
            "care, we ensure that every individual receives the attention and treatment they "
            "deserve. Our team of qualified medical professionals work tirelessly to maintain "
            "the highest standards of healthcare in our community."
        ),
    }
    return render(request, "about.html", context)


def services(request):
    """Services page view."""
    context = {
        "title": "Our Services",
        "services": [
            {
                "title": "General Consultations",
                "description": "Comprehensive medical consultations for all ages",
                "icon": "stethoscope",
            },
            {
                "title": "Preventive Care",
                "description": "Regular health checkups and screenings",
                "icon": "shield",
            },
            {
                "title": "Pediatric Care",
                "description": "Specialized healthcare for children",
                "icon": "baby",
            },
            {
                "title": "Emergency Care",
                "description": "24/7 emergency medical services",
                "icon": "ambulance",
            },
            {
                "title": "Chronic Disease Management",
                "description": "Ongoing care for chronic conditions",
                "icon": "heart",
            },
            {
                "title": "Laboratory Services",
                "description": "Comprehensive diagnostic testing",
                "icon": "flask",
            },
        ],
    }
    return render(request, "services.html", context)


def contact(request):
    """Contact page view and message submission."""
    context = {
        "title": "Contact Us",
        "contact_info": {
            "phone": "+254708101604",
            "whatsapp": "wa.me/254708101604",
            "email": "cavin.otieno012@gmail.com",
            "address": "Nairobi, Kenya",
            "hours": (
                "Monday - Friday: 8:00 AM - 6:00 PM\n"
                "Saturday: 9:00 AM - 4:00 PM\n"
                "Sunday: Emergency Only"
            ),
        },
    }

    if request.method == "POST":
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            save_contact_message(form.cleaned_data)
            logger.info("Contact message stored from %s", form.cleaned_data["email"])
            return redirect("contact_success")
        context["form"] = form
    else:
        context["form"] = ContactMessageForm()

    return render(request, "contact.html", context)


def contact_success(request):
    """Confirmation page shown after a contact message is accepted."""
    return render(request, "contact_success.html", {"title": "Message Received"})


def appointments(request):
    """Appointments page view and booking submission."""
    context = {
        "title": "Book Appointment",
        "appointment_text": (
            "Schedule your appointment with our healthcare professionals"
        ),
    }

    if request.method == "POST":
        form = AppointmentRequestForm(request.POST)
        if form.is_valid():
            create_appointment_request(form.cleaned_data)
            logger.info(
                "Appointment request stored for %s %s",
                form.cleaned_data["firstName"],
                form.cleaned_data["lastName"],
            )
            return redirect("appointment_success")
        context["form"] = form
    else:
        context["form"] = AppointmentRequestForm()

    return render(request, "appointments.html", context)


def appointment_success(request):
    """Confirmation page shown after an appointment request is accepted."""
    return render(request, "appointment_success.html", {"title": "Appointment Requested"})


def health(request):
    """Lightweight health check used by the CI pipeline and the platform."""
    database_ok = True
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:  # pragma: no cover - only reached when the database is down
        database_ok = False
        logger.exception("Database health check failed")

    payload = {
        "status": "ok" if database_ok else "degraded",
        "service": "cavin-otieno-medical-clinic",
        "database": "ok" if database_ok else "unavailable",
    }
    return JsonResponse(payload, status=200 if database_ok else 503)


def not_found(request, exception=None):
    """Branded 404 handler."""
    return render(request, "404.html", status=404)


def server_error(request):
    """Branded 500 handler."""
    return render(request, "500.html", status=500)


__all__ = [
    "about",
    "appointment_success",
    "appointments",
    "contact",
    "contact_success",
    "health",
    "home",
    "not_found",
    "server_error",
    "services",
]

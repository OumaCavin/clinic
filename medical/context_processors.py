"""
Context processor that exposes the site wide settings to every template.
"""

from django.conf import settings


def site_context(request):
    """Add site metadata and contact information to the template context."""
    phone = getattr(settings, "CONTACT_PHONE", "+254708101604")
    # WhatsApp links expect the number in international format without the
    # leading plus sign, otherwise the link resolves to an invalid contact.
    whatsapp_number = getattr(settings, "WHATSAPP_NUMBER", "254708101604").lstrip("+")

    return {
        "site_name": getattr(settings, "SITE_NAME", "Medical Clinic"),
        "site_tagline": getattr(
            settings, "SITE_TAGLINE", "Professional Healthcare"
        ),
        "site_description": getattr(
            settings, "SITE_DESCRIPTION", "Quality healthcare services"
        ),
        "contact_phone": phone,
        "contact_email": getattr(
            settings, "CONTACT_EMAIL", "cavin.otieno012@gmail.com"
        ),
        "whatsapp_link": f"wa.me/{whatsapp_number}",
        "whatsapp_number": whatsapp_number,
        "clinic_address": getattr(settings, "CLINIC_ADDRESS", "Nairobi, Kenya"),
        "linkedin_profile": "https://www.linkedin.com/in/cavin-otieno-9a841260/",
        "author_name": "Cavin Otieno",
    }

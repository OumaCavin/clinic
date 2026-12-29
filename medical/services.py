"""
Persistence helpers for the public website forms.

The views stay thin: they validate the incoming data and hand the cleaned
values to the helpers below, which own the database writes.
"""

import logging

from medical.models import AppointmentRequest, ContactMessage
from medical.utils import send_appointment_request_email

logger = logging.getLogger(__name__)

CONTACT_SUBJECTS = {
    "general": "General consultation enquiry",
    "preventive": "Preventive care enquiry",
    "pediatric": "Pediatric care enquiry",
    "emergency": "Emergency care enquiry",
    "chronic": "Chronic disease management enquiry",
    "laboratory": "Laboratory services enquiry",
    "other": "General enquiry",
}


def save_contact_message(cleaned_data):
    """Store a contact form submission and return the stored message."""
    service = cleaned_data.get("service") or ""
    message = ContactMessage.objects.create(
        name=f"{cleaned_data['firstName']} {cleaned_data['lastName']}",
        email=cleaned_data["email"],
        phone=cleaned_data.get("phone", ""),
        subject=CONTACT_SUBJECTS.get(service, "General enquiry"),
        message=cleaned_data["message"],
    )
    logger.info("Stored contact message %s from %s", message.pk, message.email)
    return message


def create_appointment_request(cleaned_data):
    """Store an appointment request and return the stored request."""
    request = AppointmentRequest.objects.create(
        first_name=cleaned_data["firstName"],
        last_name=cleaned_data["lastName"],
        email=cleaned_data["email"],
        phone=cleaned_data["phone"],
        date_of_birth=cleaned_data.get("dateOfBirth"),
        preferred_date=cleaned_data["preferredDate"],
        preferred_time=cleaned_data["preferredTime"],
        service=cleaned_data["serviceType"],
        preferred_doctor=cleaned_data.get("preferredDoctor", ""),
        reason_for_visit=cleaned_data["chiefComplaint"],
        current_medications=cleaned_data.get("currentMedications", ""),
        allergies=cleaned_data.get("allergies", ""),
        insurance_provider=cleaned_data.get("insuranceProvider", ""),
        is_emergency=cleaned_data.get("isEmergency", False),
        is_first_visit=cleaned_data.get("firstTime", False),
    )
    logger.info(
        "Stored appointment request %s for %s %s",
        request.pk,
        request.first_name,
        request.last_name,
    )

    # A mail failure must never lose the booking, so it is reported but not
    # raised.
    try:
        send_appointment_request_email(request)
    except Exception:  # noqa: BLE001
        logger.exception("Could not send the appointment confirmation email")

    return request

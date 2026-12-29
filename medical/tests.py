"""
Test suite for the Cavin Otieno Medical Clinic website.

The tests cover the public pages, the server side handling of both forms and
the health endpoint used by the CI pipeline.
"""

from datetime import timedelta

import os

from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from medical.models import (
    AppointmentRequest,
    ContactMessage,
    Department,
    Doctor,
    Service,
)


class PublicPageTests(TestCase):
    """Every public page has to render without a server error."""

    def test_home_page(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cavin Otieno Medical Clinic")

    def test_about_page(self):
        self.assertEqual(self.client.get(reverse("about")).status_code, 200)

    def test_services_page(self):
        self.assertEqual(self.client.get(reverse("services")).status_code, 200)

    def test_contact_page(self):
        self.assertEqual(self.client.get(reverse("contact")).status_code, 200)

    def test_appointments_page(self):
        self.assertEqual(self.client.get(reverse("appointments")).status_code, 200)

    def test_sitemap(self):
        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)

    def test_health_endpoint(self):
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_unknown_page_returns_404(self):
        response = self.client.get("/this-page-does-not-exist/")
        self.assertEqual(response.status_code, 404)


class SettingsTests(TestCase):
    """The environment driven configuration has to behave predictably."""

    def test_allowed_hosts_come_from_the_railway_domain(self):
        from unittest import mock

        from clinicproject import settings as settings_module

        with mock.patch.dict(
            os.environ, {"RAILWAY_PUBLIC_DOMAIN": "clinic.up.railway.app"}
        ):
            hosts = settings_module.default_allowed_hosts()

        self.assertIn("clinic.up.railway.app", hosts)

    def test_allowed_hosts_come_from_the_render_host(self):
        from unittest import mock

        from clinicproject import settings as settings_module

        with mock.patch.dict(
            os.environ,
            {"RENDER_EXTERNAL_HOSTNAME": "clinic.onrender.com"},
            clear=False,
        ):
            hosts = settings_module.default_allowed_hosts()

        self.assertIn("clinic.onrender.com", hosts)

    def test_static_storage_falls_back_when_the_manifest_is_missing(self):
        import pathlib
        import tempfile
        from unittest import mock

        from clinicproject import settings as settings_module

        with tempfile.TemporaryDirectory() as folder:
            with mock.patch.object(
                settings_module, "STATIC_ROOT", pathlib.Path(folder)
            ):
                backend = settings_module.static_storage_backend()

        self.assertEqual(
            backend, "whitenoise.storage.CompressedStaticFilesStorage"
        )

    def test_static_storage_uses_the_manifest_when_it_is_present(self):
        import pathlib
        import tempfile
        from unittest import mock

        from clinicproject import settings as settings_module

        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            (root / "staticfiles.json").write_text("{}", encoding="utf-8")
            with mock.patch.object(settings_module, "STATIC_ROOT", root):
                backend = settings_module.static_storage_backend()

        self.assertEqual(
            backend, "whitenoise.storage.CompressedManifestStaticFilesStorage"
        )

    def test_the_smtp_backend_is_detected(self):
        from clinicproject import settings as settings_module

        self.assertTrue(
            settings_module.is_smtp_backend(
                "django.core.mail.backends.smtp.EmailBackend"
            )
        )
        self.assertFalse(
            settings_module.is_smtp_backend(
                "django.core.mail.backends.console.EmailBackend"
            )
        )
        self.assertFalse(
            settings_module.is_smtp_backend("clinicproject.mail.NullEmailBackend")
        )

    def test_local_hosts_are_used_without_a_platform(self):
        from unittest import mock

        from clinicproject import settings as settings_module

        environment = {
            key: value
            for key, value in os.environ.items()
            if key not in ("RAILWAY_PUBLIC_DOMAIN", "RENDER_EXTERNAL_HOSTNAME")
        }
        with mock.patch.dict(os.environ, environment, clear=True):
            hosts = settings_module.default_allowed_hosts()

        self.assertIn("localhost", hosts)
        self.assertIn("127.0.0.1", hosts)


class ReferenceDataTests(TestCase):
    """The seed migration has to populate the reference data."""

    def test_reference_data_is_seeded(self):
        self.assertTrue(Department.objects.exists())
        self.assertTrue(Doctor.objects.exists())
        self.assertTrue(Service.objects.exists())


class ContactFormTests(TestCase):
    """The contact form validates and stores a message."""

    def payload(self):
        return {
            "firstName": "Amina",
            "lastName": "Wanjiru",
            "email": "amina@example.com",
            "phone": "+254712345678",
            "service": "general",
            "message": "I would like to book a general consultation.",
            "privacy": "on",
        }

    def test_valid_submission_stores_the_message(self):
        response = self.client.post(reverse("contact"), self.payload())

        self.assertRedirects(response, reverse("contact_success"))
        self.assertEqual(ContactMessage.objects.count(), 1)

        message = ContactMessage.objects.first()
        self.assertEqual(message.name, "Amina Wanjiru")
        self.assertEqual(message.email, "amina@example.com")
        self.assertEqual(message.status, "new")

    def test_missing_required_fields_are_rejected(self):
        response = self.client.post(reverse("contact"), {})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required")
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_invalid_email_is_rejected(self):
        payload = self.payload()
        payload["email"] = "not-an-email"

        response = self.client.post(reverse("contact"), payload)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enter a valid email address")
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_privacy_consent_is_required(self):
        payload = self.payload()
        payload.pop("privacy")

        response = self.client.post(reverse("contact"), payload)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please accept the privacy policy")
        self.assertEqual(ContactMessage.objects.count(), 0)


class AppointmentFormTests(TestCase):
    """The appointment form validates and stores a request."""

    def payload(self):
        return {
            "firstName": "Brian",
            "lastName": "Kimani",
            "email": "brian@example.com",
            "phone": "+254733445566",
            "dateOfBirth": "1990-05-12",
            "preferredDate": (timezone.localdate() + timedelta(days=7)).isoformat(),
            "preferredTime": "09:30",
            "serviceType": "general",
            "chiefComplaint": "Recurring headaches for the past two weeks.",
            "currentMedications": "",
            "allergies": "",
            "insuranceProvider": "AAR",
            "preferredDoctor": "dr_otieno",
            "privacy": "on",
        }

    def test_valid_submission_stores_the_request(self):
        response = self.client.post(reverse("appointments"), self.payload())

        self.assertRedirects(response, reverse("appointment_success"))
        self.assertEqual(AppointmentRequest.objects.count(), 1)

        request = AppointmentRequest.objects.first()
        self.assertEqual(request.full_name, "Brian Kimani")
        self.assertEqual(request.service, "general")
        self.assertEqual(request.preferred_time.hour, 9)
        self.assertEqual(request.preferred_time.minute, 30)
        self.assertEqual(request.status, "new")

    def test_required_fields_are_enforced(self):
        response = self.client.post(reverse("appointments"), {})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required")
        self.assertEqual(AppointmentRequest.objects.count(), 0)

    def test_past_date_is_rejected(self):
        payload = self.payload()
        payload["preferredDate"] = (
            timezone.localdate() - timedelta(days=1)
        ).isoformat()

        response = self.client.post(reverse("appointments"), payload)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please choose a date that has not passed")
        self.assertEqual(AppointmentRequest.objects.count(), 0)

    def test_future_date_of_birth_is_rejected(self):
        payload = self.payload()
        payload["dateOfBirth"] = (
            timezone.localdate() + timedelta(days=30)
        ).isoformat()

        response = self.client.post(reverse("appointments"), payload)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Date of birth cannot be in the future")
        self.assertEqual(AppointmentRequest.objects.count(), 0)

    def test_short_phone_number_is_rejected(self):
        payload = self.payload()
        payload["phone"] = "123"

        response = self.client.post(reverse("appointments"), payload)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please enter a valid phone number")
        self.assertEqual(AppointmentRequest.objects.count(), 0)

    def test_booking_sends_a_confirmation_email(self):
        from django.core import mail

        self.client.post(reverse("appointments"), self.payload())

        self.assertEqual(len(mail.outbox), 1)
        recipients = mail.outbox[0].to
        self.assertIn("brian@example.com", recipients)
        self.assertIn(settings.CONTACT_EMAIL, recipients)

    def test_emergency_flag_is_stored(self):
        payload = self.payload()
        payload["isEmergency"] = "on"

        self.client.post(reverse("appointments"), payload)

        self.assertTrue(AppointmentRequest.objects.first().is_emergency)


class SecurityTests(TestCase):
    """The form endpoints have to reject requests without a CSRF token."""

    def test_appointment_post_without_csrf_token_is_rejected(self):
        client = self.client_class(enforce_csrf_checks=True)

        response = client.post(reverse("appointments"), {})

        self.assertEqual(response.status_code, 403)
        self.assertEqual(AppointmentRequest.objects.count(), 0)

    def test_contact_post_without_csrf_token_is_rejected(self):
        client = self.client_class(enforce_csrf_checks=True)

        response = client.post(reverse("contact"), {})

        self.assertEqual(response.status_code, 403)
        self.assertEqual(ContactMessage.objects.count(), 0)

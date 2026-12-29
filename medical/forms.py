"""
Forms used by the public website.

The form field names match the identifiers used in the HTML templates so the
existing Bootstrap markup can be reused without rewriting every input tag.
Server side validation is authoritative: the browser only improves the
experience, it never decides whether a request is valid.
"""

from django import forms


APPOINTMENT_TIME_CHOICES = [
    ("08:00", "8:00 AM"),
    ("08:30", "8:30 AM"),
    ("09:00", "9:00 AM"),
    ("09:30", "9:30 AM"),
    ("10:00", "10:00 AM"),
    ("10:30", "10:30 AM"),
    ("11:00", "11:00 AM"),
    ("11:30", "11:30 AM"),
    ("12:00", "12:00 PM"),
    ("12:30", "12:30 PM"),
    ("13:00", "1:00 PM"),
    ("13:30", "1:30 PM"),
    ("14:00", "2:00 PM"),
    ("14:30", "2:30 PM"),
    ("15:00", "3:00 PM"),
    ("15:30", "3:30 PM"),
    ("16:00", "4:00 PM"),
    ("16:30", "4:30 PM"),
    ("17:00", "5:00 PM"),
    ("17:30", "5:30 PM"),
]

SERVICE_CHOICES = [
    ("general", "General Consultation"),
    ("preventive", "Preventive Care"),
    ("pediatric", "Pediatric Care"),
    ("emergency", "Emergency Care"),
    ("chronic", "Chronic Disease Management"),
    ("laboratory", "Laboratory Services"),
    ("followup", "Follow-up Visit"),
    ("specialist", "Specialist Consultation"),
    ("other", "Other"),
]

DOCTOR_CHOICES = [
    ("", "No preference"),
    ("dr_otieno", "Dr. Cavin Otieno"),
    ("available", "Any available doctor"),
]


class AppointmentRequestForm(forms.Form):
    """Validates a public appointment request."""

    firstName = forms.CharField(max_length=100, label="First name")
    lastName = forms.CharField(max_length=100, label="Last name")
    email = forms.EmailField(label="Email address")
    phone = forms.CharField(max_length=20, label="Phone number")
    dateOfBirth = forms.DateField(
        required=False,
        label="Date of birth",
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    preferredDate = forms.DateField(
        label="Preferred appointment date",
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    preferredTime = forms.ChoiceField(
        choices=APPOINTMENT_TIME_CHOICES, label="Preferred time"
    )
    serviceType = forms.ChoiceField(choices=SERVICE_CHOICES, label="Service type")
    chiefComplaint = forms.CharField(
        label="Reason for visit",
        widget=forms.Textarea(attrs={"rows": 4}),
    )
    currentMedications = forms.CharField(
        required=False, label="Current medications", widget=forms.Textarea(attrs={"rows": 3})
    )
    allergies = forms.CharField(
        required=False, label="Known allergies", widget=forms.Textarea(attrs={"rows": 3})
    )
    insuranceProvider = forms.CharField(required=False, label="Insurance provider")
    preferredDoctor = forms.ChoiceField(
        required=False, choices=DOCTOR_CHOICES, label="Preferred doctor"
    )
    isEmergency = forms.BooleanField(required=False, label="Emergency")
    firstTime = forms.BooleanField(required=False, label="First visit")
    privacy = forms.BooleanField(
        required=True, label="Privacy policy consent", error_messages={"required": "Please accept the privacy policy to continue."}
    )

    def clean_preferredDate(self):
        """Reject appointment dates that have already passed."""
        from django.utils import timezone

        appointment_date = self.cleaned_data["preferredDate"]
        if appointment_date < timezone.localdate():
            raise forms.ValidationError("Please choose a date that has not passed.")
        return appointment_date

    def clean_phone(self):
        """Keep the phone number in a shape that can be dialled."""
        phone = self.cleaned_data["phone"].strip()
        digits = "".join(character for character in phone if character.isdigit())
        if len(digits) < 9:
            raise forms.ValidationError("Please enter a valid phone number.")
        return phone

    def clean_dateOfBirth(self):
        """Reject a date of birth in the future."""
        from django.utils import timezone

        birth_date = self.cleaned_data.get("dateOfBirth")
        if birth_date and birth_date > timezone.localdate():
            raise forms.ValidationError("Date of birth cannot be in the future.")
        return birth_date


class ContactMessageForm(forms.Form):
    """Validates a message sent through the contact page."""

    firstName = forms.CharField(max_length=100, label="First name")
    lastName = forms.CharField(max_length=100, label="Last name")
    email = forms.EmailField(label="Email address")
    phone = forms.CharField(required=False, label="Phone number")
    service = forms.ChoiceField(
        required=False,
        choices=[("", "Not specified")] + SERVICE_CHOICES[:6],
        label="Service of interest",
    )
    message = forms.CharField(
        label="Message", widget=forms.Textarea(attrs={"rows": 5})
    )
    privacy = forms.BooleanField(
        required=True, label="Privacy policy consent", error_messages={"required": "Please accept the privacy policy to continue."}
    )

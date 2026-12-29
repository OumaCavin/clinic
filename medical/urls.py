from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("services/", views.services, name="services"),
    path("contact/", views.contact, name="contact"),
    path("contact/success/", views.contact_success, name="contact_success"),
    path("appointments/", views.appointments, name="appointments"),
    path(
        "appointments/success/",
        views.appointment_success,
        name="appointment_success",
    ),
    path("health/", views.health, name="health"),
]

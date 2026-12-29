# Screenshots

All screenshots were captured with a real Chromium browser against a gunicorn
server running in production mode, with `DEBUG=False`, the manifest static
storage active and the same start command the deployment uses.

| View | File |
| --- | --- |
| Homepage, desktop | [home-desktop.jpg](screenshots/home-desktop.jpg) |
| Homepage, mobile | [home-mobile.jpg](screenshots/home-mobile.jpg) |
| Mobile navigation open | [home-mobile-menu.jpg](screenshots/home-mobile-menu.jpg) |
| About the clinic, desktop | [about-desktop.jpg](screenshots/about-desktop.jpg) |
| About the clinic, mobile | [about-mobile.jpg](screenshots/about-mobile.jpg) |
| Medical services, desktop | [services-desktop.jpg](screenshots/services-desktop.jpg) |
| Medical services, mobile | [services-mobile.jpg](screenshots/services-mobile.jpg) |
| Contact page, desktop | [contact-desktop.jpg](screenshots/contact-desktop.jpg) |
| Contact page, mobile | [contact-mobile.jpg](screenshots/contact-mobile.jpg) |
| Appointment booking, desktop | [appointments-desktop.jpg](screenshots/appointments-desktop.jpg) |
| Appointment booking, mobile | [appointments-mobile.jpg](screenshots/appointments-mobile.jpg) |
| Form validation errors | [appointments-validation-desktop.jpg](screenshots/appointments-validation-desktop.jpg) |
| Appointment confirmation | [appointment-success-desktop.jpg](screenshots/appointment-success-desktop.jpg) |
| Message received | [contact-success-desktop.jpg](screenshots/contact-success-desktop.jpg) |
| Error handling, 404 page | [404-desktop.jpg](screenshots/404-desktop.jpg) |

## What the browser run verified

Every page returned a 200 response and rendered a visible heading and the
clinic name. The 404 handler returned a 404 with the branded error page. The
booking form rejected an incomplete submission with the errors shown next to
each field, and accepted a complete submission with a redirect to the
confirmation page. The contact form behaved the same way. The mobile
navigation toggle opened the collapsed menu. The run finished with no
JavaScript console errors and no failed network requests.

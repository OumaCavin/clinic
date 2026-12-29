"""End to end browser test for the Cavin Otieno Medical Clinic website.

The script drives a real Chromium browser against a running server, exercises
both public forms end to end and captures the screenshots used in the README.

Usage
-----
Start the application the same way the deployment does, then run the script:

    export DJANGO_DEBUG=False
    export DJANGO_SECRET_KEY="a-long-random-value-for-the-local-run"
    export DJANGO_ALLOWED_HOSTS="localhost,127.0.0.1"
    export SECURE_SSL_REDIRECT=False

    python manage.py collectstatic --noinput
    gunicorn clinicproject.wsgi:application --bind 127.0.0.1:8000 --workers 2 &

    python scripts/e2e_smoke_test.py

Environment variables
---------------------
BASE_URL   Base address of the running site, defaults to http://127.0.0.1:8000
SHOT_DIR   Directory for the screenshots, defaults to docs/screenshots
"""

import json
import os
import sys
from datetime import date, timedelta

from playwright.sync_api import sync_playwright

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000")
SHOT_DIR = os.environ.get("SHOT_DIR", "docs/screenshots")
DESKTOP = {"width": 1440, "height": 900}
MOBILE = {"width": 390, "height": 844}

results = []
console_errors = []
failed_requests = []


def record(name, ok, detail=""):
    """Record the outcome of a single check."""
    results.append({"name": name, "ok": ok, "detail": detail})
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}{(' - ' + detail) if detail else ''}")


def main():
    """Run the whole browser suite and return the process exit code."""
    os.makedirs(SHOT_DIR, exist_ok=True)
    tomorrow = (date.today() + timedelta(days=6)).isoformat()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=["--no-sandbox"])
        context = browser.new_context(viewport=DESKTOP, device_scale_factor=1)
        page = context.new_page()

        def on_console(message):
            if message.type == "error":
                location = message.location or {}
                console_errors.append(
                    f"{message.text} @ {location.get('url', 'unknown')}"
                )

        page.on("console", on_console)
        page.on(
            "requestfailed",
            lambda request: failed_requests.append(
                f"{request.method} {request.url} - {request.failure}"
            ),
        )

        pages = [
            ("home", "/"),
            ("about", "/about/"),
            ("services", "/services/"),
            ("contact", "/contact/"),
            ("appointments", "/appointments/"),
        ]

        for name, path in pages:
            response = page.goto(f"{BASE_URL}{path}", wait_until="networkidle")
            status = response.status if response else 0
            record(f"page {path} responds", status == 200, f"status={status}")

            heading = page.locator("h1").first
            visible = heading.is_visible() if heading.count() else False
            record(f"page {path} has a visible heading", bool(visible))

            body = page.inner_text("body")
            record(
                f"page {path} shows the clinic name",
                "Cavin Otieno Medical Clinic" in body,
            )

            page.screenshot(path=f"{SHOT_DIR}/{name}-desktop.jpg", full_page=True, type="jpeg", quality=90)

        response = page.goto(
            f"{BASE_URL}/this-page-is-missing/", wait_until="networkidle"
        )
        record(
            "missing page returns 404",
            response.status == 404,
            f"status={response.status}",
        )
        page.screenshot(path=f"{SHOT_DIR}/404-desktop.jpg", full_page=True, type="jpeg", quality=90)

        # An incomplete submission has to be rejected with visible errors.
        page.goto(f"{BASE_URL}/appointments/", wait_until="networkidle")
        page.fill("#firstName", "Test")
        page.click("button[type=submit]")
        page.wait_for_load_state("networkidle")

        body = page.inner_text("body")
        record("appointment form reports missing fields", "This field is required" in body)
        record(
            "invalid appointment was not accepted",
            page.url.rstrip("/") == f"{BASE_URL}/appointments",
            page.url,
        )
        page.screenshot(
            path=f"{SHOT_DIR}/appointments-validation-desktop.jpg",
            full_page=True,
            type="jpeg",
            quality=90,
        )

        # A complete submission has to be stored and confirmed.
        page.goto(f"{BASE_URL}/appointments/", wait_until="networkidle")
        page.fill("#firstName", "Amina")
        page.fill("#lastName", "Wanjiru")
        page.fill("#email", "amina.wanjiru@example.com")
        page.fill("#phone", "+254712345678")
        page.fill("#dateOfBirth", "1992-03-14")
        page.fill("#preferredDate", tomorrow)
        page.select_option("#preferredTime", "09:30")
        page.select_option("#serviceType", "general")
        page.fill(
            "#chiefComplaint",
            "Persistent headaches and dizziness for the past week.",
        )
        page.fill("#currentMedications", "None")
        page.fill("#allergies", "Penicillin")
        page.fill("#insuranceProvider", "AAR Insurance")
        page.select_option("#preferredDoctor", "dr_otieno")
        page.check("#privacy")
        page.click("button[type=submit]")
        page.wait_for_load_state("networkidle")

        record(
            "valid appointment redirects to the confirmation page",
            page.url.rstrip("/") == f"{BASE_URL}/appointments/success",
            page.url,
        )
        body = page.inner_text("body")
        record(
            "confirmation page explains the next step",
            "appointment request is in" in body,
        )
        page.screenshot(
            path=f"{SHOT_DIR}/appointment-success-desktop.jpg",
            full_page=True,
            type="jpeg",
            quality=90,
        )

        page.goto(f"{BASE_URL}/contact/", wait_until="networkidle")
        page.fill("#firstName", "Brian")
        page.fill("#lastName", "Kimani")
        page.fill("#email", "brian.kimani@example.com")
        page.fill("#phone", "+254733445566")
        page.select_option("#service", "preventive")
        page.fill("#message", "I would like to book a health screening appointment.")
        page.check("#privacy")
        page.click("button[type=submit]")
        page.wait_for_load_state("networkidle")

        record(
            "valid contact message redirects to the confirmation page",
            page.url.rstrip("/") == f"{BASE_URL}/contact/success",
            page.url,
        )
        body = page.inner_text("body")
        record(
            "contact confirmation page thanks the visitor",
            "your message is with us" in body,
        )
        page.screenshot(
            path=f"{SHOT_DIR}/contact-success-desktop.jpg",
            full_page=True,
            type="jpeg",
            quality=90,
        )

        mobile_context = browser.new_context(
            viewport=MOBILE,
            device_scale_factor=1,
            is_mobile=True,
            has_touch=True,
        )
        mobile_page = mobile_context.new_page()
        for name, path in pages:
            mobile_page.goto(f"{BASE_URL}{path}", wait_until="networkidle")
            mobile_page.screenshot(
                path=f"{SHOT_DIR}/{name}-mobile.jpg", full_page=True, type="jpeg", quality=90
            )
        record("mobile pages captured", True)

        mobile_page.goto(f"{BASE_URL}/", wait_until="networkidle")
        toggle = mobile_page.locator(".navbar-toggler")
        record("mobile navigation toggle is visible", toggle.is_visible())
        toggle.click()
        mobile_page.wait_for_timeout(700)
        record("mobile navigation opens", mobile_page.locator("#navbarNav").is_visible())
        mobile_page.screenshot(path=f"{SHOT_DIR}/home-mobile-menu.jpg", type="jpeg", quality=90)

        browser.close()

    ignored = [
        error
        for error in console_errors
        if "favicon" not in error.lower() and "this-page-is-missing" not in error
    ]
    record("no JavaScript console errors", not ignored, "; ".join(ignored[:3]))
    record("no failed network requests", not failed_requests, "; ".join(failed_requests[:3]))

    summary = {
        "base_url": BASE_URL,
        "total": len(results),
        "passed": sum(1 for result in results if result["ok"]),
        "failed": sum(1 for result in results if not result["ok"]),
        "results": results,
        "console_errors": console_errors,
        "failed_requests": failed_requests,
    }
    os.makedirs(".build", exist_ok=True)
    with open(".build/e2e-report.json", "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)

    print("\n" + "=" * 60)
    print(f"PASSED: {summary['passed']} / {summary['total']}")
    print(f"FAILED: {summary['failed']}")
    print("=" * 60)
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

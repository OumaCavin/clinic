"""
Sitemap for the medical clinic website.
"""

from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class StaticViewSitemap(Sitemap):
    """Sitemap covering the public pages of the website."""

    changefreq = "weekly"
    priority = 0.5

    def items(self):
        """Public pages that should appear in the sitemap."""
        return [
            "home",
            "about",
            "services",
            "contact",
            "appointments",
        ]

    def location(self, item):
        """Resolve the URL of a page."""
        return reverse(item)

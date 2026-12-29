"""
Email backends used when no mailbox is configured.
"""

from django.core.mail.backends.base import BaseEmailBackend


class NullEmailBackend(BaseEmailBackend):
    """Accepts the messages and discards them.

    The cloud deployment uses this backend when no mailbox is configured, so
    that a booking request never waits for an unreachable mail server and the
    clinical details of the request are never written to the application log.
    The operator is told about the undelivered confirmation instead.
    """

    def send_messages(self, email_messages):
        """Discard every message and report that nothing was delivered."""
        return 0

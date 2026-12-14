"""
@description: Utility functions for the application.
"""
import re
import sys
from sqlalchemy import text
from app.db import database as db
from app.shared import log, config


# =======================================[ Functions ]=======================================
def handle_exit(sig, frame):
    """ Proper Shutdown Handler """
    log.info(f"Received signal {sig}, shutting down gracefully...")
    sys.exit(0)


def get_prediction_logs():
    """ Fetch all logs from SQLite DB """
    if db.ENGINE is None:
        raise RuntimeError("Database engine is not initialized.")

    with db.ENGINE.connect() as conn:
        result = conn.execute(text("SELECT * FROM prediction_logs"))
        rows = [dict(row._mapping) for row in result]
    return rows


def is_junk_email(subject: str, body: str = None, from_email: str = None) -> bool:
    """ Returns True if the email is considered junk based on certain criteria """
    subject = subject.lower() if subject else ""
    body = body.lower() if body else ""
    from_email = from_email.lower() if from_email else ""

    regex_invalid_sub = re.compile(
        r"""^(
            \s*                             # Empty or whitespace-only
            | \d+                           # All digits
            | [^\w\s]+                      # All special characters (no letters/digits)
            | [^\x20-\x7E\x09\x0A\x0D]      # Non-ASCII characters
        )$""", re.VERBOSE
    )

    # Check for junk keywords in the subject or body
    # Check for suspicious domains in the sender's email
    # Check for an empty subject, minimum subject length, invalid ASCII characters in the subject
    return any([
        any(keyword in subject for keyword in config.JUNK_SUBJECT_BODY_KEYWORDS),
        any(keyword in body for keyword in config.JUNK_SUBJECT_BODY_KEYWORDS),
        any(from_email.endswith(f".{domain}") for domain in config.SUSPICIOUS_DOMAINS),
        (not subject or
         len(subject) < config.MIN_SUBJECT_LENGTH or
         regex_invalid_sub.match(subject))
    ])
# ===========================================================================================

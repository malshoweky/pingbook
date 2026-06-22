"""Authentication helpers for the API and admin CLI."""

import config


def verify_api_key(headers):
    """Return True if the X-API-Key header matches the configured key."""
    key = headers.get("X-API-Key") or headers.get("x-api-key")
    return key == config.API_KEY


def verify_admin_password(password):
    """Return True if the password matches the configured admin password."""
    return password == config.ADMIN_PASSWORD

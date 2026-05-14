"""Validation helpers.

Regular expressions are used here as one of the required advanced Python
features. The patterns stay small and focused so validation remains readable.
"""

import re

from utils.exceptions import ValidationError


NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z .'-]{1,79}$")


def validate_positive_id(value, field_name):
    """Return a positive integer id or raise ValidationError."""
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field_name} must be an integer") from exc

    if parsed <= 0:
        raise ValidationError(f"{field_name} must be positive")
    return parsed


def validate_name(name):
    """Return a clean user name if it matches the project rules."""
    if not isinstance(name, str):
        raise ValidationError("name must be a string")

    clean_name = name.strip()
    if not NAME_PATTERN.match(clean_name):
        raise ValidationError("name must start with a letter and contain 2-80 valid characters")
    return clean_name


def validate_title(title):
    """Return a non-empty title."""
    if not isinstance(title, str) or not title.strip():
        raise ValidationError("title must be a non-empty string")
    return title.strip()


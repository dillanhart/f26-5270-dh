"""Checks that a Widget Request (already parsed from JSON) matches widgetRequest-schema.json.

Write the checks by hand rather than using the jsonschema library, so the
Lambda package needs nothing beyond what the Lambda runtime already has.
"""
import re

# Your Consumer's processor matches on these values (see processor.py).
REQUEST_TYPES = {"create", "update", "delete"}
REQUIRED_FIELDS = ("type", "requestId", "widgetId", "owner")
OPTIONAL_STRING_FIELDS = ("label", "description")
ALLOWED_FIELDS = set(REQUIRED_FIELDS) | set(OPTIONAL_STRING_FIELDS) | {"otherAttributes"}
OWNER_PATTERN = re.compile(r"[A-Za-z ]+")


class ValidationError(Exception):
    """Raised when a request is invalid.

    `errors` is a dict mapping each field that has a problem to a message about it,
    e.g. {"owner": "...", "otherAttributes[1]": "..."}.
    """

    def __init__(self, errors):
        super().__init__("; ".join(f"{field}: {message}" for field, message in errors.items()))
        self.errors = dict(errors)


def validate_widget_request(data):
    """Raise ValidationError listing every problem with `data`. Return None if it is valid."""
    if not isinstance(data, dict):
        raise ValidationError({"body": "Request body must be a JSON object"})

    errors = {}

    for field in REQUIRED_FIELDS:
        if field not in data:
            errors[field] = f"Required field {field} missing from the input"
        elif not _is_non_empty_string(data[field]):
            errors[field] = f"Required field {field} must be a non-empty string"

    # Only check type and owner further if they passed the required-field check.
    if "type" not in errors and data["type"] not in REQUEST_TYPES:
        errors["type"] = f"Request type {data['type']} must be one of {sorted(REQUEST_TYPES)}"

    if "owner" not in errors and not _check_owner_pattern(data["owner"]):
        errors["owner"] = "Owner may contain only letters and spaces"

    # label and description are optional, but must be strings when present.
    label = data.get("label")
    description = data.get("description")
    if label is not None and not isinstance(label, str):
        errors["label"] = "Label is not a string"
    if description is not None and not isinstance(description, str):
        errors["description"] = "Description is not a string"

    if "otherAttributes" in data:
        errors.update(_other_attribute_errors(data["otherAttributes"]))

    # The Consumer does Widget(**fields), so an unknown field would crash it later.
    for field in sorted(set(data) - ALLOWED_FIELDS):
        errors[field] = "Not a Widget Request field"

    if errors:
        raise ValidationError(errors)


def _other_attribute_errors(attributes):
    """Return a dict of error messages for the otherAttributes value (empty dict if it's fine).

    Keys are "otherAttributes" if the value isn't a list, or "otherAttributes[<index>]"
    for each bad item. It must be a list, and every item must be a dict with a
    string "name" and a string "value".
    """
    errors = {}
    if isinstance(attributes, list):
        for index, item in enumerate(attributes):
            if not (isinstance(item, dict)
                    and isinstance(item.get("name"), str)
                    and isinstance(item.get("value"), str)):
                errors[f"otherAttributes[{index}]"] = "Item must have a string name and a string value"
    else:
        errors["otherAttributes"] = "Other Attribute is not a list"
    return errors


def _is_non_empty_string(value):
    if not isinstance(value, str): return False
    return value.strip() != ""


def _check_owner_pattern(value):
    if not isinstance(value, str): return False
    return OWNER_PATTERN.fullmatch(value) is not None

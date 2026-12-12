import pytest

from widget_request_handler.validation import ValidationError, validate_widget_request


def valid_request(**changes):
    """A valid create request; pass keyword arguments to change or add fields."""
    request = {
        "type": "create",
        "requestId": "r1",
        "widgetId": "w1",
        "owner": "Mary Matthews",
        "label": "JWJYY",
        "description": "a widget",
        "otherAttributes": [{"name": "color", "value": "blue"}],
    }
    request.update(changes)
    return request


def errors_for(request):
    """Validate a request that should fail and return its errors dict ({field: message})."""
    with pytest.raises(ValidationError) as caught:
        validate_widget_request(request)
    return caught.value.errors


# --- Examples: one passing case and one failing case -------------------------

@pytest.mark.parametrize("request_type", ["create", "update", "delete"])
def test_accepts_each_request_type(request_type):
    validate_widget_request(valid_request(type=request_type))   # no exception == pass


@pytest.mark.parametrize("field", ["type", "requestId", "widgetId", "owner"])
def test_rejects_missing_required_field(field):
    request = valid_request()
    del request[field]
    assert field in errors_for(request)


# --- TODO: write these (the message text should match whatever your code produces) ---

def test_accepts_request_with_only_required_fields():
    # TODO: a delete request with just type, requestId, widgetId, owner is valid
    ...


def test_rejects_body_that_is_not_an_object():
    # TODO: try a list, a string, None (parametrize it like the examples above)
    ...


def test_rejects_empty_or_non_string_required_field():
    # TODO: "", "   ", and a number, for each required field
    ...


def test_rejects_unknown_type():
    # TODO: e.g. "WidgetCreateRequest" (the old producer's naming) should be rejected
    ...


def test_rejects_owner_with_other_characters():
    # TODO: digits, dashes, underscores
    ...


def test_rejects_non_string_label_or_description():
    ...


def test_rejects_bad_other_attributes():
    # TODO: not a list; an item missing "name"; an item whose "value" is a number
    ...


def test_rejects_unknown_field():
    ...


def test_reports_every_problem_at_once():
    # TODO: a request with several problems gets all of them in errors, not just the first
    ...

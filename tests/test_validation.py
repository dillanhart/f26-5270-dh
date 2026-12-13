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


# --- More cases ----------------------------------------------------------------

def test_accepts_request_with_only_required_fields():
    validate_widget_request({"type": "delete", "requestId": "r1", "widgetId": "w1", "owner": "Bob"})


@pytest.mark.parametrize("not_an_object", [[], "text", 5, None])
def test_rejects_body_that_is_not_an_object(not_an_object):
    assert errors_for(not_an_object) == {"body": "Request body must be a JSON object"}


def test_rejects_empty_or_non_string_required_field():
    errors = errors_for(valid_request(type="", owner=""))
    assert set(errors) == {"type", "owner"}


def test_rejects_unknown_type():
    assert "type" in errors_for(valid_request(type="Curate"))


def test_rejects_owner_with_other_characters():
    assert "owner" in errors_for(valid_request(owner="Mary-Matthews"))


def test_rejects_non_string_label_or_description():
    errors = errors_for(valid_request(label=12, description=34))
    assert set(errors) == {"label", "description"}


def test_rejects_bad_other_attributes():
    errors = errors_for(valid_request(otherAttributes=[{"name": "color", "value": 12}]))
    assert set(errors) == {"otherAttributes[0]"}


def test_rejects_unknown_field():
    assert set(errors_for(valid_request(Favorite="True"))) == {"Favorite"}


def test_reports_every_problem_at_once():
    errors = errors_for(valid_request(owner="Mary-M", label=12, Favorite="True"))
    assert set(errors) == {"owner", "label", "Favorite"}

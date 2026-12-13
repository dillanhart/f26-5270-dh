import json

import pytest
from botocore.exceptions import ClientError

from widget_request_handler.service import WidgetRequestService, make_response, parse_body
from widget_request_handler.validation import ValidationError

REQUEST = {"type": "create", "requestId": "r1", "widgetId": "w1", "owner": "Mary Matthews", "label": "JWJYY"}


class FakeQueue:
    """Stands in for RequestQueue, so these tests don't need SQS or moto.

    It records every request it is given in `sent`, and returns "message-1" as the
    message id. FakeQueue(error=...) raises that error from send() instead, to
    pretend SQS failed. (Same idea as FakeStore in your HW7 test_processor.py.)
    """

    def __init__(self, error=None):
        self.sent = []
        self.error = error

    def send(self, request):
        if self.error:
            raise self.error
        self.sent.append(request)
        return "message-1"


def event_with_body(body):
    """A minimal API Gateway event. `body` is passed through as-is, so give it a STRING
    (e.g. json.dumps(REQUEST)), or None / "" / "not json" to test the error cases."""
    return {"httpMethod": "POST", "path": "/widget-requests", "body": body}


def response_body(response):
    """The response's body is a JSON string; this turns it back into a dict for assertions."""
    return json.loads(response["body"])


# A ClientError like the one boto3 raises when SQS refuses a request.
SQS_ERROR = ClientError({"Error": {"Code": "AccessDenied", "Message": "denied"}}, "SendMessage")


# --- Examples ---------------------------------------------------------------------

def test_valid_request_is_queued_and_accepted():
    queue = FakeQueue()

    response = WidgetRequestService(queue).handle(event_with_body(json.dumps(REQUEST)))

    assert queue.sent == [REQUEST]                       # it reached the queue, unchanged
    assert response["statusCode"] == 202
    assert response_body(response) == {"message": "Widget Request accepted",
                                       "requestId": "r1", "messageId": "message-1"}


def test_make_response_has_the_api_gateway_shape():
    assert make_response(400, {"a": 1}) == {
        "statusCode": 400,
        "headers": {"Content-Type": "application/json"},
        "body": '{"a": 1}',
    }


# --- TODO: write these (same pattern as the first example: arrange, act, assert) ---

def test_invalid_request_returns_400_and_is_not_queued():
    # TODO: send a request that fails validation, e.g. json.dumps({"type": "create"}).
    #   Assert: statusCode is 400, queue.sent == [] (nothing queued), and the response
    #   body's "errors" dict has the fields that failed (e.g. "requestId" in it).
    ...


def test_body_that_is_not_json_returns_400():
    # TODO: event_with_body("{not json"); assert 400 and "body" in response_body(...)["errors"]
    ...


def test_missing_body_returns_400():
    # TODO: try both None and "" (parametrize, like section 1)
    ...


def test_queue_failure_returns_500():
    # TODO: WidgetRequestService(FakeQueue(error=SQS_ERROR)), send a VALID request.
    #   Assert 500 and that the body includes "requestId": "r1".
    ...


def test_parse_body_returns_the_parsed_json():
    # TODO: parse_body(event_with_body(json.dumps(REQUEST))) == REQUEST
    ...


def test_parse_body_raises_validation_error_for_missing_body():
    # TODO: with pytest.raises(ValidationError): parse_body(event_with_body(None))
    ...

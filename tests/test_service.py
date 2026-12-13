import json

import pytest
from botocore.exceptions import ClientError

from widget_request_handler.service import WidgetRequestService, make_response, parse_body
from widget_request_handler.validation import ValidationError

REQUEST = {"type": "create", "requestId": "r1", "widgetId": "w1", "owner": "Mary Matthews", "label": "JWJYY"}
BAD_REQUEST = {"type": "duplicate", "requestId": "r1", "widgetId": "w1", "owner": "Mary Matthews", "label": "JWJYY"}
BAD_REQUEST2 = {"type": "create", "requestId": "r1", "widgetId": "w1", "owner": "Mary Matthews", "label": "JWJYY"}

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


def test_valid_request_is_queued_and_accepted():
    queue = FakeQueue()

    response = WidgetRequestService(queue).handle(event_with_body(json.dumps(REQUEST)))

    assert queue.sent == [REQUEST]
    assert response["statusCode"] == 202
    assert response_body(response) == {"message": "Widget Request accepted",
                                       "requestId": "r1", "messageId": "message-1"}


def test_make_response_has_the_api_gateway_shape():
    assert make_response(400, {"a": 1}) == {
        "statusCode": 400,
        "headers": {"Content-Type": "application/json"},
        "body": '{"a": 1}',
    }


def test_invalid_request_returns_400_and_is_not_queued():
    queue = FakeQueue()

    response = WidgetRequestService(queue).handle(event_with_body(json.dumps(BAD_REQUEST)))
    assert response["statusCode"] == 400


def test_body_that_is_not_json_returns_400():
    queue = FakeQueue()

    response = WidgetRequestService(queue).handle(event_with_body("{not json"))
    assert response["statusCode"] == 400


@pytest.mark.parametrize("body", [None, ""])
def test_missing_body_returns_400(body):
    response = WidgetRequestService(FakeQueue()).handle(event_with_body(body))

    assert response["statusCode"] == 400
    assert response_body(response)["errors"] == {"body": "Request body is missing"}


def test_queue_failure_returns_500():
    queue = FakeQueue(SQS_ERROR)

    response = WidgetRequestService(queue).handle(event_with_body(json.dumps(REQUEST)))
    assert response["statusCode"] == 500


def test_parse_body_returns_the_parsed_json():
    event = event_with_body(json.dumps(REQUEST))
    result = parse_body(event)

    assert result == REQUEST


def test_parse_body_raises_validation_error_for_missing_body():
    with pytest.raises(ValidationError):
        parse_body(event_with_body(None))

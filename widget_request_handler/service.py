"""Turns an API Gateway event into a queued Widget Request and an HTTP response.

STATUS CODES THIS API USES
--------------------------
    202 Accepted     - request is on the queue (202, not 200, because the widget is
                       changed later, when a Consumer processes it)
    400 Bad Request  - client's fault: no body, not JSON, or failed validation
    500 Server Error - our fault: couldn't put it on the queue (SQS raised ClientError)
"""
import json
import logging

from botocore.exceptions import ClientError

from widget_request_handler.validation import ValidationError, validate_widget_request

logger = logging.getLogger(__name__)


class WidgetRequestService:
    """Does the work for one API call. Given a RequestQueue (section 2), so tests can pass a fake one."""

    def __init__(self, queue):
        self.queue = queue

    def handle(self, event):
        """Take an API Gateway event and return an API Gateway response dict (see top of file)."""

        # TODO 1
        try:
            request = parse_body(event)
            validate_widget_request(request)

        except ValidationError as error:
            logger.warning("Rejected request: %s", error)
            return make_response(400, {"message": "Invalid Widget Request", "errors": error.errors})

        try:
            message_id = self.queue.send(request)
        except ClientError:
            logger.exception("Could not queue request %s", request["requestId"])
            return make_response(500, { "message" : "Could not submit widget request", "requestId": request["requestId"]})

        # TODO 3
        return make_response(202, { "message" : "Widget Request accepted", "requestId": request["requestId"], "messageId" : message_id})


def parse_body(event):
    """Return the event's body as a dict/list/etc (whatever the JSON holds).
    """

    body = event.get("body")
    if body is None or body == "":
        raise ValidationError({"body": "Request body is missing"})
    try:
        return json.loads(body)
    except json.JSONDecodeError:
        raise ValidationError({"body": "Request body is not valid JSON"})


def make_response(status_code, body):
    """Build the response dict described at the top of the file. `body` is a dict; json.dumps it."""
    # TODO 5
    response = {"statusCode" : int, "headers": {"Content-Type": "application/json"}, "body": str}

    response["statusCode"] = status_code
    response["body"] = json.dumps(body)
    return response

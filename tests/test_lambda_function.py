"""Runs the real lambda_handler with the saved test events (test-events/*.json) against fake SQS.

These are the closest thing to running in AWS without paying for it: real handler, real
service, real RequestQueue, real boto3 client - only SQS itself is faked by moto.
"""
import json
from pathlib import Path

import boto3
import pytest
from moto import mock_aws

from models import WidgetRequest                     # your HW7 Consumer's model
from widget_request_handler import lambda_function

EVENTS = Path(__file__).parent.parent / "test-events"


@pytest.fixture
def queue_url(monkeypatch):
    """Create a fake queue and point the handler at it, like the Lambda console settings would.

    monkeypatch.setenv sets an environment variable for this test only, and undoes it after.
    The fake AWS keys stop boto3 from ever finding (or using) your real Learner Lab credentials.
    """
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    with mock_aws():
        url = boto3.client("sqs").create_queue(QueueName="requests")["QueueUrl"]
        monkeypatch.setenv("REQUEST_QUEUE_URL", url)
        # get_service() caches the service in a global; reset it so each test builds a fresh
        # one with this test's fake queue (otherwise it would keep the previous test's).
        monkeypatch.setattr(lambda_function, "_service", None)
        yield url


def load_event(name):
    """Read test-events/<name>-event.json into a dict."""
    return json.loads((EVENTS / f"{name}-event.json").read_text())


def queued_bodies(url):
    """The Body strings of every message on the fake queue."""
    messages = boto3.client("sqs").receive_message(QueueUrl=url, MaxNumberOfMessages=10).get("Messages", [])
    return [message["Body"] for message in messages]


# --- Example ---------------------------------------------------------------------

def test_create_event_is_accepted_and_queued(queue_url):
    event = load_event("create")

    response = lambda_function.lambda_handler(event, None)   # None: the handler doesn't use context

    assert response["statusCode"] == 202
    assert [json.loads(body) for body in queued_bodies(queue_url)] == [json.loads(event["body"])]


# --- TODO: write these ---------------------------------------------------------------

def test_update_and_delete_events_are_accepted_and_queued(queue_url):
    # TODO: once you've made update-event.json and delete-event.json, parametrize the
    #   example above over ["create", "update", "delete"] instead of writing this separately.
    ...


def test_queued_message_can_be_read_by_the_consumer(queue_url):
    # TODO: the whole point of HW8 is that your HW7 Consumer reads what this puts on the queue.
    #   Run the create event through the handler, take the queued body, json.loads it, and
    #   build WidgetRequest.from_dict(...) from it (that's what processor.py does).
    #   Assert its .type is "create" and its .widget.widgetId matches the event's.
    ...


def test_invalid_event_is_rejected_and_nothing_is_queued(queue_url):
    # TODO: load your invalid event; assert 400 and queued_bodies(queue_url) == []
    ...


def test_service_is_built_once_and_reused(queue_url):
    # TODO: get_service() called twice returns the SAME object (use `is`, not ==)
    ...

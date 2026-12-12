import json

import boto3
import pytest
from botocore.exceptions import ClientError
from moto import mock_aws

from widget_request_handler.request_queue import RequestQueue

REQUEST = {"type": "create", "requestId": "r1", "widgetId": "w1", "owner": "Mary Matthews"}


@pytest.fixture
def sqs():
    """A moto (fake) SQS client with one queue named "requests"."""
    with mock_aws():
        client = boto3.client("sqs", region_name="us-east-1")
        client.create_queue(QueueName="requests")
        yield client


def queue_url(sqs):
    return sqs.get_queue_url(QueueName="requests")["QueueUrl"]


def received_messages(sqs):
    return sqs.receive_message(QueueUrl=queue_url(sqs), MaxNumberOfMessages=10).get("Messages", [])


# --- Example -----------------------------------------------------------------

def test_send_puts_one_message_on_the_queue(sqs):
    RequestQueue(sqs, queue_url(sqs)).send(REQUEST)

    assert len(received_messages(sqs)) == 1


# --- TODO: write these ---------------------------------------------------------

def test_message_body_is_the_request_as_json(sqs):
    # TODO: json.loads the received message's "Body" and compare it to REQUEST
    ...


def test_send_returns_the_sqs_message_id(sqs):
    # TODO: the id send() returns equals the received message's "MessageId"
    ...


def test_send_raises_client_error_when_queue_does_not_exist(sqs):
    # TODO: build a RequestQueue with a URL for a queue that doesn't exist
    #   (e.g. replace "requests" in the real URL with "missing") and use pytest.raises(ClientError)
    ...

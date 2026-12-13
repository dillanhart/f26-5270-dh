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


def test_send_puts_one_message_on_the_queue(sqs):
    RequestQueue(sqs, queue_url(sqs)).send(REQUEST)

    assert len(received_messages(sqs)) == 1


def test_message_body_is_the_request_as_json(sqs):
    RequestQueue(sqs, queue_url(sqs)).send(REQUEST)
    messages = sqs.receive_message(QueueUrl=queue_url(sqs), MaxNumberOfMessages=10).get("Messages", [])
    assert json.loads(messages[0]["Body"]) == REQUEST


def test_send_returns_the_sqs_message_id(sqs):
    message_id = RequestQueue(sqs, queue_url(sqs)).send(REQUEST)
    return_id = received_messages(sqs)[0]["MessageId"]
    assert return_id == message_id


def test_send_raises_client_error_when_queue_does_not_exist(sqs):
    missing_url = queue_url(sqs).replace("requests", "missing")
    queue = RequestQueue(sqs, missing_url)
    with pytest.raises(ClientError):
        queue.send(REQUEST)

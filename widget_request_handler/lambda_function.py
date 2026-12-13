"""Lambda entry point.

In the Lambda console, set:
    Handler:                widget_request_handler.lambda_function.lambda_handler
                            (package . file . function - Lambda imports it like Python would)
    Environment variable:   REQUEST_QUEUE_URL = the URL of your cs5270-requests queue

HOW LAMBDA RUNS THIS FILE
-------------------------
Lambda starts a container, imports this module ONCE, then calls lambda_handler(event, context)
for each request. The same container is reused for many calls ("warm starts"), so anything
built at module level or cached in a global survives between calls. Creating the boto3 client
once and reusing it is faster and is AWS's recommended practice.
Search: "AWS Lambda execution environment reuse" / "Lambda handler in Python".

    event   - the API Gateway event dict (same shape as in service.py's docstring)
    context - info about the invocation (request id, time left...). Not needed here.
"""
import logging
import os

import boto3

from widget_request_handler.request_queue import RequestQueue
from widget_request_handler.service import WidgetRequestService

# Lambda already attaches a handler to the ROOT logger that sends output to CloudWatch Logs.
# Setting the root logger's level to INFO lets your logger.info(...) lines from every module show up.
logging.getLogger().setLevel(logging.INFO)
logger = logging.getLogger(__name__)

_service = None   # built on the first call, then reused while the container stays warm


def get_service():
    """Return the WidgetRequestService, building it the first time this is called."""
    global _service   # needed so the assignment below changes the module-level _service
    if _service is None:
        # TODO 1: read the queue URL from the environment: os.environ["REQUEST_QUEUE_URL"]
        #   (os.environ is a dict of environment variables; Lambda fills it from the
        #   function's configuration. Use [...] not .get(), so a missing setting fails loudly.)

        # TODO 2: build a real SQS client: boto3.client("sqs")
        #   No region or keys needed: inside Lambda, boto3 picks them up from the
        #   function's environment and its IAM role (LabRole).

        # TODO 3: build the RequestQueue (section 2) from the client and URL, then the
        #   WidgetRequestService (section 3) from the queue, and store it in _service.
        ...
    return _service


def lambda_handler(event, context):
    """Called by Lambda for every API request. Keep it this small: all logic lives in the service."""
    # TODO 4: log one INFO line about the incoming call (event["httpMethod"] and event["path"]
    #   are handy; use event.get(...) so a hand-made test event without them doesn't crash).

    # TODO 5: response = get_service().handle(event)

    # TODO 6: log the response's statusCode, then return the response.
    ...

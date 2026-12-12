"""Sends Widget Requests to the SQS request queue."""
import json
import logging

logger = logging.getLogger(__name__)


class RequestQueue:
    """Wraps the SQS client so the rest of the Lambda code never calls SQS directly.

    Like your HW7 SqsRequestSource, it is given its client, so tests can pass a moto client.
    """

    def __init__(self, sqs_client, queue_url):
        # TODO 1: keep the client and the queue URL on self.
        ...

    def send(self, request):
        """Put one Widget Request (a dict that already passed validation) on the queue.

        Returns the SQS message id. Lets any botocore ClientError propagate: the
        service (section 3) decides what HTTP response that becomes.
        """
        # TODO 2: call self.sqs.send_message(QueueUrl=..., MessageBody=...).
        #   MessageBody must be a string: turn the dict into JSON text.
        #   It must be the same format your Consumer reads (processor.py does json.loads on it).

        # TODO 3: get the message id out of the response (look at what send_message returns
        #   in the boto3 docs, or print the response in a test).

        # TODO 4: log one INFO line with the requestId and the message id, then return the id.
        ...

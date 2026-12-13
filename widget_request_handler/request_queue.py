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
        self.client = sqs_client
        self.url = queue_url

    def send(self, request):
        """Put one Widget Request (a dict that already passed validation) on the queue.

        Returns the SQS message id. Lets any botocore ClientError propagate: the
        service (section 3) decides what HTTP response that becomes.
        """
        response = self.client.send_message(QueueUrl=self.url, MessageBody=json.dumps(request))

        # TODO 3: get the message id out of the response (look at what send_message returns
        #   in the boto3 docs, or print the response in a test).
        message_id = response.get("MessageId")
        # TODO 4: log one INFO line with the requestId and the message id, then return the id.
        logger.info("Queued request %s as message %s", request["requestId"], message_id)
        return message_id

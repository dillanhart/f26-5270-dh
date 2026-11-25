# CS5270 HW7 – Widget Consumer

A Python program that reads Widget Requests from an SQS queue or an S3 bucket (Bucket 2) and applies them to widgets stored either in another S3 bucket (Bucket 3) or in a DynamoDB table. It handles create, update and delete requests. It can run directly on your machine or in a Docker container, locally or on AWS ECS.

## Requirements

- Python 3.10 or newer (developed with 3.14)
- AWS credentials, either in `~/.aws/credentials` or in environment variables, with access to the request queue or bucket and to the widget bucket or table
- Java, only for running the instructor-provided `producer.jar`
- Docker, only for building and running the container image

## Setup

From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run `source .venv/bin/activate` in each new terminal before using the commands below.

## Running the Consumer

Read requests from the SQS queue and store widgets in DynamoDB:

```bash
python cli.py -rq cs5270-requests -dwt widgets
```

Read requests from an S3 bucket and store widgets in another S3 bucket, stopping after 60 seconds:

```bash
python cli.py -rb <request-bucket> -wb <widget-bucket> -mrt 60000
```

| Option | Meaning | Default |
|---|---|---|
| `-p`, `--profile` | AWS profile for credentials | none: boto3 uses its usual credential lookup (environment variables, `~/.aws/credentials`, IAM role) |
| `-r`, `--region` | AWS region | `us-east-1` |
| `-rq`, `--request-queue` | Name of the SQS queue that holds the requests | one of `-rq` / `-rb` is required |
| `-rb`, `--request-bucket` | Bucket 2, which holds the requests | one of `-rq` / `-rb` is required |
| `-wb`, `--widget-bucket` | Store widgets in this S3 bucket | one of `-wb` / `-dwt` is required |
| `-dwt`, `--dynamodb-widget-table` | Store widgets in this DynamoDB table | one of `-wb` / `-dwt` is required |
| `-mrt`, `--max-runtime` | Stop after this many milliseconds; `0` runs until Ctrl+C | `0` |
| `-pi`, `--poll-interval` | Milliseconds to wait when no request is available | `100` |
| `-l`, `--log-file` | Log file path | `logs/consumer.log` |
| `-v`, `--verbose` | Log at DEBUG level | off |

`python cli.py --help` prints the same list. Log messages go to the log file and to the console.

### Reading from SQS

- The Consumer looks up the queue's URL from its name when it starts.
- It reads up to 10 messages per call to SQS and uses long polling (waiting up to 20 seconds for messages), then hands the cached messages to the processor one at a time.
- Each message is deleted from the queue, using its receipt handle, after it has been processed. A message is deleted even when processing fails, so a request that can never succeed (such as an update for a widget that doesn't exist) is not received again and again. The failure is logged.

### How requests are applied

| Request | DynamoDB | S3 |
|---|---|---|
| `create` | Writes the widget, replacing any existing widget with the same id | Writes the widget as JSON, replacing any existing object |
| `update` | Changes only the attributes present in the request; attributes not in the request are kept. An empty or missing `label` or `description` leaves the old value in place. | Replaces the whole stored object with the widget from the request |
| `delete` | Deletes the widget | Deletes the widget's object |

An update or delete for a widget that doesn't exist fails with `WidgetNotFoundError`, which the Consumer logs. Other AWS errors (for example, expired credentials) are logged unchanged.

### Where widgets are stored

- **S3:** each widget is saved as JSON at `widgets/{owner}/{widgetId}`, where `{owner}` is the owner's name in lower case with spaces replaced by dashes (`Mary Matthews` → `mary-matthews`).
- **DynamoDB:** the table's partition key must be named `id` (a string). Each entry in `otherAttributes` becomes its own top-level attribute on the item.

### System test with the Producer

Start two Consumers in separate terminals, then generate requests in a third. The producer's `-rq` option takes the queue's full URL:

```bash
python cli.py -rq cs5270-requests -dwt widgets
python cli.py -rq cs5270-requests -dwt widgets
java -jar producer.jar -rq https://sqs.us-east-1.amazonaws.com/<account-id>/cs5270-requests -mwr 150
```

## Running in Docker

### Build the image

```bash
docker build -t consumer:1.0 .
```

The image runs `python cli.py -rq cs5270-requests -dwt widgets` by default. Arguments given after the image name in `docker run` replace those defaults.

### Credentials

The container has no `~/.aws` folder, so pass credentials in as environment variables. Create a file named `aws.env` (it is listed in `.gitignore` and `.dockerignore`, so it is never committed or copied into the image):

```
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_SESSION_TOKEN=...
AWS_DEFAULT_REGION=us-east-1
```

The variable names must be in upper case. Learner Lab credentials expire, so update this file whenever you update `~/.aws/credentials`.

### Run

```bash
docker run --rm --env-file aws.env consumer:1.0                    # in the foreground
docker run -d --env-file aws.env --name consumer1 consumer:1.0     # in the background
docker logs -f consumer1
docker stop consumer1 && docker rm consumer1
```

### Push to ECR

With the [Amazon ECR credential helper](https://github.com/awslabs/amazon-ecr-credential-helper) installed and configured in `~/.docker/config.json`:

```bash
docker tag consumer:1.0 <account-id>.dkr.ecr.us-east-1.amazonaws.com/cs5270:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/cs5270:latest
```

## Running the tests

```bash
pytest tests/ -v
```

The tests use `moto` to fake SQS, S3 and DynamoDB, so they don't need AWS credentials or touch real resources.

## Project layout

| File | Responsibility |
|---|---|
| `cli.py` | Parses command-line arguments, sets up logging, builds the components and starts the Consumer |
| `models.py` | `Widget` and `WidgetRequest` data classes, plus conversion to an S3 key, JSON and a DynamoDB item |
| `request_source.py` | `RequestSource` interface, with `SqsRequestSource` (batched, long-polling reads from a queue) and `S3RequestSource` (reads and deletes the request with the smallest key) |
| `widget_store.py` | `WidgetStore` interface (save, update, delete), with `S3WidgetStore` and `DynamoWidgetStore` implementations, and `WidgetNotFoundError` |
| `processor.py` | `RequestProcessor`, which parses a request and calls the store method for its type |
| `consumer.py` | `Consumer`, the polling loop: get a request, process it, acknowledge it, or wait and try again |
| `Dockerfile` | Builds the container image |
| `tests/` | One pytest file per module |

The request source and widget store are passed into the Consumer as interfaces, so the SQS source was added without changing the processor, and the Consumer only needed the acknowledge step.

## Questions (Step 8)

**1. Why is it possible that Update and Delete Widget Requests may fail, even when you were running just one Consumer?**

Standard SQS queues do not guarantee message order and only guarantee at-least-once delivery. Messages are stored redundantly across multiple servers, so even with one Consumer, an Update or Delete request for a widget can be received before the Create request for that widget. A message can also be delivered more than once, so a duplicate Delete fails because the widget was already deleted. Reading messages in batches of 10 can also mix up the order further.

**2. How would this possible behavior impact the design of distributed applications that use queues?**

Distributed applications that use standard queues can't assume messages arrive in order or exactly once. The consumers need to be idempotent, so processing a message twice is harmless, and need to tolerate out-of-order messages, for example by letting a failed message become visible again and retrying it later, with a dead-letter queue for messages that keep failing. If strict ordering is required, a FIFO queue (with message groups) can be used, but at the cost of lower throughput. Techniques like conditional writes or version numbers on requests can also help detect and handle stale or duplicate requests.

## Credits

This project was developed with help from Claude, an AI assistant by Anthropic.

HW6:

- `cli.py` was written by Claude, and later extended by me to wire the components together.
- The `Widget` class in `models.py` (S3 key, JSON and DynamoDB conversion) was written by Claude.
- The design of the other modules and their tests was suggested by Claude as code skeletons with blanks, which I completed, debugged and tested myself.

HW7:

- I wrote the update and delete methods in `widget_store.py` and their tests, with Claude reviewing my code and explaining the DynamoDB and S3 calls. Claude corrected the error types in the final version.
- Claude provided the `SqsRequestSource` skeleton (I filled in the caching), the changes to `consumer.py` and `cli.py`, the updated `FakeSource` and the SQS and CLI tests, which I added and debugged.
- Claude provided the `Dockerfile` and `.dockerignore`, and wrote this README. I answered the questions for step 8, which claude helped edit to be more complete and flowing.

Libraries used: [boto3](https://github.com/boto/boto3) for AWS access, [moto](https://github.com/getmoto/moto) for faking AWS in tests, and [pytest](https://pytest.org) for running the tests.

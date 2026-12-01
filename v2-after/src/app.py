import json
import os
import uuid

import boto3
from aws_lambda_powertools import Logger

logger = Logger(service="tickets")
table = boto3.resource("dynamodb").Table(os.environ["TABLE"])


# LAYER A: fix at the source. The event is NOT logged (log_event defaults to
# False) and only non-sensitive identifiers reach the logs.
@logger.inject_lambda_context
def handler(event, context):
    # Deliberate canary route used to prove the data protection policy (Layer B)
    # works independently of developer discipline. Remove it in real systems.
    if event.get("httpMethod") == "GET" and event.get("path") == "/canary":
        logger.info("canary contact canary@example.com card 4111 1111 1111 1111")
        return {"statusCode": 200, "body": json.dumps({"canary": "logged"})}

    body = json.loads(event["body"])
    ticket_id = str(uuid.uuid4())
    try:
        # Same behaviour as before: a caller-supplied "id" overrides ticket_id.
        item = {"id": ticket_id, **body}
        table.put_item(Item=item)
    except Exception as e:
        logger.error("ticket_save_failed", ticket_id=ticket_id, error_type=type(e).__name__)
        return {"statusCode": 500, "body": json.dumps({"error": "could not save ticket"})}

    logger.info("ticket_saved", ticket_id=ticket_id)
    return {"statusCode": 201, "body": json.dumps({"id": item["id"]})}

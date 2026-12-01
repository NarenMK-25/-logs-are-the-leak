import json
import os
import uuid

import boto3

table = boto3.resource("dynamodb").Table(os.environ["TABLE"])


def handler(event, context):
    # LEAK 1: dumps the entire request (body + headers) into CloudWatch Logs
    print("Received event:", json.dumps(event))

    body = json.loads(event["body"])
    try:
        item = {"id": str(uuid.uuid4()), **body}
        table.put_item(Item=item)
    except Exception as e:
        # LEAK 2: customer email in the error path
        print(f"Failed to save ticket for {body.get('email')}: {e}")
        return {"statusCode": 500, "body": json.dumps({"error": "could not save ticket"})}

    return {"statusCode": 201, "body": json.dumps({"id": item["id"]})}

import json
import boto3
from decimal import Decimal
from boto3.dynamodb.conditions import Key
from datetime import datetime, timezone
import uuid

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("shopnova-dev-orders")


def decimal_default(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps(body, default=decimal_default)
    }


def lambda_handler(event, context):

    method = event.get("requestContext", {}).get("http", {}).get("method")

    if not method:
        method = event.get("httpMethod")

    path_parameters = event.get("pathParameters") or {}

    # GET /orders/{userId}
    if method == "GET":

        user_id = path_parameters.get("userId")

        if not user_id:
            return response(400, {
                "message": "userId is required"
            })

        result = table.query(
            IndexName="userId-index",
            KeyConditionExpression=Key("userId").eq(user_id)
        )

        return response(200, {
            "orders": result.get("Items", [])
        })

    # POST /orders
    if method == "POST":

        body = json.loads(event.get("body") or "{}")

        user_id = body["userId"]
        items = body.get("items", [])
        total = body.get("total", 0)

        order_id = "ORD-" + uuid.uuid4().hex[:10].upper()

        order = {
            "orderId": order_id,
            "userId": user_id,
            "items": items,
            "total": Decimal(str(total)),
            "status": "PLACED",
            "createdAt": datetime.now(timezone.utc).isoformat()
        }

        table.put_item(Item=order)

        return response(200, order)

    return response(400, {
        "message": "Unsupported method"
    })
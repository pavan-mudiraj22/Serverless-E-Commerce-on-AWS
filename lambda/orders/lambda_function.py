import json
import os
import uuid
import boto3

from decimal import Decimal
from boto3.dynamodb.conditions import Key
from datetime import datetime, timezone


dynamodb = boto3.resource("dynamodb")

orders_table = dynamodb.Table(
    os.environ["ORDERS_TABLE"]
)

sqs = boto3.client("sqs")

ORDER_QUEUE_URL = os.environ["ORDER_QUEUE_URL"]


def decimal_default(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "GET,POST,OPTIONS"
        },
        "body": json.dumps(body, default=decimal_default)
    }


def lambda_handler(event, context):

    method = event.get(
        "requestContext", {}
    ).get(
        "http", {}
    ).get("method")

    if not method:
        method = event.get("httpMethod")

    path_parameters = event.get("pathParameters") or {}

    # OPTIONS
    if method == "OPTIONS":
        return response(200, {
            "message": "OK"
        })

    # =====================================================
    # GET /orders/{userId}
    # =====================================================

    if method == "GET":

        user_id = path_parameters.get("userId")

        if not user_id:
            return response(400, {
                "message": "userId is required"
            })

        try:

            result = orders_table.query(
                IndexName="userId-index",
                KeyConditionExpression=Key(
                    "userId"
                ).eq(user_id)
            )

            return response(200, {
                "userId": user_id,
                "orders": result.get("Items", [])
            })

        except Exception as e:

            print("GET orders error:", str(e))

            return response(500, {
                "message": "Failed to load orders"
            })

    # =====================================================
    # POST /orders
    # =====================================================

    if method == "POST":

        try:

            body = json.loads(
                event.get("body") or "{}"
            )

            user_id = body.get("userId")
            items = body.get("items", [])
            total = body.get("total", 0)

            if not user_id:
                return response(400, {
                    "message": "userId is required"
                })

            if not items:
                return response(400, {
                    "message": "Order must contain items"
                })

            total = Decimal(str(total))

            if total <= 0:
                return response(400, {
                    "message": "Order total must be greater than 0"
                })

            order_id = (
                "ORD-" +
                uuid.uuid4().hex[:10].upper()
            )

            created_at = datetime.now(
                timezone.utc
            ).isoformat()

            order = {
                "orderId": order_id,
                "userId": user_id,
                "items": items,
                "total": total,
                "status": "PLACED",
                "createdAt": created_at
            }

            # 1. Save order
            orders_table.put_item(
                Item=order
            )

            # 2. Send order to SQS
            message = {
                "orderId": order_id,
                "userId": user_id
            }

            sqs.send_message(
                QueueUrl=ORDER_QUEUE_URL,
                MessageBody=json.dumps(message)
            )

            print(
                f"Order {order_id} created and sent to SQS"
            )

            # 3. Return response
            return response(201, {
                "message": "Order created successfully",
                "order": order
            })

        except Exception as e:

            print("POST orders error:", str(e))

            return response(500, {
                "message": "Failed to create order",
                "error": str(e)
            })

    return response(405, {
        "message": "Method not allowed"
    })
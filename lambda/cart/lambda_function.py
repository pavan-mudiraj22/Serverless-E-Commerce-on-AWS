import json
import boto3
from decimal import Decimal
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("shopnova-dev-cart")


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

    if method == "POST":

        body = json.loads(event.get("body") or "{}")

        user_id = body["userId"]
        product_id = body["productId"]
        quantity = int(body.get("quantity", 1))

        table.put_item(
            Item={
                "userId": user_id,
                "productId": product_id,
                "quantity": quantity
            }
        )

        return response(200, {
            "message": "Item added to cart"
        })

    if method == "GET":

        user_id = path_parameters.get("userId")

        if not user_id:
            return response(400, {
                "message": "userId is required"
            })

        result = table.query(
            KeyConditionExpression=Key("userId").eq(user_id)
        )

        return response(200, {
            "items": result.get("Items", [])
        })

    return response(400, {
        "message": "Unsupported method"
    })
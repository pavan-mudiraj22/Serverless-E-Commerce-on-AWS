import json
import os
import boto3
from decimal import Decimal


dynamodb = boto3.resource("dynamodb")

table = dynamodb.Table(
    os.environ["PRODUCTS_TABLE"]
)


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
            "Access-Control-Allow-Methods": "GET,OPTIONS"
        },

        "body": json.dumps(
            body,
            default=decimal_default
        )
    }


def lambda_handler(event, context):

    method = (
        event
        .get("requestContext", {})
        .get("http", {})
        .get("method")
    )

    if not method:
        method = event.get(
            "httpMethod",
            "GET"
        )

    path_parameters = (
        event.get("pathParameters") or {}
    )

    product_id = path_parameters.get(
        "productId"
    )

    # --------------------------------------------------
    # OPTIONS
    # --------------------------------------------------

    if method == "OPTIONS":
        return response(200, {
            "message": "OK"
        })

    # --------------------------------------------------
    # Only GET allowed
    # --------------------------------------------------

    if method != "GET":
        return response(405, {
            "message": "Method not allowed"
        })

    try:

        # --------------------------------------------------
        # GET /products/{productId}
        # --------------------------------------------------

        if product_id:

            result = table.get_item(
                Key={
                    "productId": product_id
                }
            )

            item = result.get("Item")

            if not item:
                return response(404, {
                    "message": "Product not found"
                })

            return response(200, item)

        # --------------------------------------------------
        # GET /products
        # --------------------------------------------------

        result = table.scan()

        items = result.get(
            "Items",
            []
        )

        return response(200, {
            "products": items
        })

    except Exception as e:

        print(
            "Products Lambda error:",
            str(e)
        )

        return response(500, {
            "message": "Failed to load products"
        })
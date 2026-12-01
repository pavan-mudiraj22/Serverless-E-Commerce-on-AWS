import json
import os
import boto3
from decimal import Decimal
from boto3.dynamodb.conditions import Key


dynamodb = boto3.resource("dynamodb")

table = dynamodb.Table(
    os.environ["CART_TABLE"]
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
            "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS"
        },
        "body": json.dumps(
            body,
            default=decimal_default
        )
    }


def lambda_handler(event, context):

    method = event.get(
        "requestContext",
        {}
    ).get(
        "http",
        {}
    ).get(
        "method"
    )

    if not method:
        method = event.get("httpMethod")

    path_parameters = event.get("pathParameters") or {}

    # --------------------------------------------------
    # OPTIONS
    # CORS preflight
    # --------------------------------------------------

    if method == "OPTIONS":
        return response(
            200,
            {"message": "OK"}
        )

    # --------------------------------------------------
    # POST /cart
    # Add product to cart
    # --------------------------------------------------

    if method == "POST":

        try:
            body = json.loads(
                event.get("body") or "{}"
            )

            user_id = body.get("userId")
            product_id = body.get("productId")

            try:
                quantity = int(
                    body.get("quantity", 1)
                )
            except (TypeError, ValueError):
                return response(
                    400,
                    {"message": "Quantity must be a number"}
                )

            if not user_id or not product_id:
                return response(
                    400,
                    {
                        "message": "userId and productId are required"
                    }
                )

            if quantity <= 0:
                return response(
                    400,
                    {
                        "message": "Quantity must be greater than 0"
                    }
                )

            # Check if product already exists
            existing = table.get_item(
                Key={
                    "userId": user_id,
                    "productId": product_id
                }
            )

            if "Item" in existing:

                old_quantity = int(
                    existing["Item"].get(
                        "quantity",
                        0
                    )
                )

                new_quantity = old_quantity + quantity

                table.update_item(
                    Key={
                        "userId": user_id,
                        "productId": product_id
                    },
                    UpdateExpression="SET quantity = :q",
                    ExpressionAttributeValues={
                        ":q": new_quantity
                    }
                )

                return response(
                    200,
                    {
                        "message": "Cart quantity updated",
                        "productId": product_id,
                        "quantity": new_quantity
                    }
                )

            # Add new product
            table.put_item(
                Item={
                    "userId": user_id,
                    "productId": product_id,
                    "quantity": quantity
                }
            )

            return response(
                201,
                {
                    "message": "Item added to cart",
                    "productId": product_id,
                    "quantity": quantity
                }
            )

        except Exception as e:

            print(
                "POST /cart error:",
                str(e)
            )

            return response(
                500,
                {
                    "message": "Failed to add item to cart"
                }
            )

    # --------------------------------------------------
    # GET /cart/{userId}
    # Get user's cart
    # --------------------------------------------------

    if method == "GET":

        user_id = path_parameters.get("userId")

        if not user_id:
            return response(
                400,
                {
                    "message": "userId is required"
                }
            )

        try:

            result = table.query(
                KeyConditionExpression=
                Key("userId").eq(user_id)
            )

            items = result.get(
                "Items",
                []
            )

            total_quantity = sum(
                int(
                    item.get(
                        "quantity",
                        0
                    )
                )
                for item in items
            )

            return response(
                200,
                {
                    "userId": user_id,
                    "items": items,
                    "itemCount": len(items),
                    "totalQuantity": total_quantity
                }
            )

        except Exception as e:

            print(
                "GET /cart error:",
                str(e)
            )

            return response(
                500,
                {
                    "message": "Failed to load cart"
                }
            )

    # --------------------------------------------------
    # PUT /cart/{userId}/{productId}
    # Update quantity
    # --------------------------------------------------

    if method == "PUT":

        user_id = path_parameters.get("userId")
        product_id = path_parameters.get("productId")

        if not user_id or not product_id:
            return response(
                400,
                {
                    "message": "userId and productId are required"
                }
            )

        try:

            body = json.loads(
                event.get("body") or "{}"
            )

            try:
                quantity = int(
                    body.get("quantity", 1)
                )
            except (TypeError, ValueError):
                return response(
                    400,
                    {
                        "message": "Quantity must be a number"
                    }
                )

            if quantity <= 0:
                return response(
                    400,
                    {
                        "message": "Quantity must be greater than 0"
                    }
                )

            # Check item exists
            existing = table.get_item(
                Key={
                    "userId": user_id,
                    "productId": product_id
                }
            )

            if "Item" not in existing:
                return response(
                    404,
                    {
                        "message": "Product not found in cart"
                    }
                )

            table.update_item(
                Key={
                    "userId": user_id,
                    "productId": product_id
                },
                UpdateExpression="SET quantity = :q",
                ExpressionAttributeValues={
                    ":q": quantity
                }
            )

            return response(
                200,
                {
                    "message": "Cart quantity updated",
                    "productId": product_id,
                    "quantity": quantity
                }
            )

        except Exception as e:

            print(
                "PUT /cart error:",
                str(e)
            )

            return response(
                500,
                {
                    "message": "Failed to update cart"
                }
            )

    # --------------------------------------------------
    # DELETE /cart/{userId}/{productId}
    # Remove one product
    #
    # DELETE /cart/{userId}
    # Clear entire cart
    # --------------------------------------------------

    if method == "DELETE":

        user_id = path_parameters.get("userId")
        product_id = path_parameters.get("productId")

        if not user_id:
            return response(
                400,
                {
                    "message": "userId is required"
                }
            )

        try:

            # Remove one product
            if product_id:

                existing = table.get_item(
                    Key={
                        "userId": user_id,
                        "productId": product_id
                    }
                )

                if "Item" not in existing:
                    return response(
                        404,
                        {
                            "message": "Product not found in cart"
                        }
                    )

                table.delete_item(
                    Key={
                        "userId": user_id,
                        "productId": product_id
                    }
                )

                return response(
                    200,
                    {
                        "message": "Item removed from cart",
                        "productId": product_id
                    }
                )

            # Clear entire cart
            result = table.query(
                KeyConditionExpression=
                Key("userId").eq(user_id)
            )

            items = result.get(
                "Items",
                []
            )

            with table.batch_writer() as batch:

                for item in items:

                    batch.delete_item(
                        Key={
                            "userId": item["userId"],
                            "productId": item["productId"]
                        }
                    )

            return response(
                200,
                {
                    "message": "Cart cleared",
                    "deletedItems": len(items)
                }
            )

        except Exception as e:

            print(
                "DELETE /cart error:",
                str(e)
            )

            return response(
                500,
                {
                    "message": "Failed to update cart"
                }
            )

    # --------------------------------------------------
    # Unsupported method
    # --------------------------------------------------

    return response(
        405,
        {
            "message": "Method not allowed"
        }
    )
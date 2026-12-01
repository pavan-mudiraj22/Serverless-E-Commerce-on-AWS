import json
import os
import boto3
from datetime import datetime, timezone


dynamodb = boto3.resource("dynamodb")

orders = dynamodb.Table(
    os.environ["ORDERS_TABLE"]
)

events = boto3.client("events")

event_bus = os.environ["EVENT_BUS"]


def lambda_handler(event, context):

    print("Received SQS event:")
    print(json.dumps(event))

    for record in event.get("Records", []):

        try:

            message = json.loads(
                record["body"]
            )

            order_id = message["orderId"]
            user_id = message["userId"]

            print(
                f"Processing order: {order_id}"
            )

            # ---------------------------------------------
            # Update order status
            # ---------------------------------------------

            orders.update_item(
                Key={
                    "orderId": order_id
                },

                UpdateExpression="""
                    SET #s = :s,
                        processedAt = :t
                """,

                ExpressionAttributeNames={
                    "#s": "status"
                },

                ExpressionAttributeValues={
                    ":s": "PROCESSED",
                    ":t": datetime.now(
                        timezone.utc
                    ).isoformat()
                }
            )

            # ---------------------------------------------
            # Send EventBridge event
            # ---------------------------------------------

            result = events.put_events(
                Entries=[
                    {
                        "EventBusName": event_bus,
                        "Source": "shopnova.orders",
                        "DetailType": "OrderProcessed",
                        "Detail": json.dumps({
                            "orderId": order_id,
                            "userId": user_id
                        })
                    }
                ]
            )

            print(
                "EventBridge response:",
                result
            )

            print(
                f"Order {order_id} processed successfully"
            )

        except Exception as e:

            print(
                "Order Worker error:",
                str(e)
            )

            # Important:
            # Let SQS retry the message
            raise

    return {
        "statusCode": 200,
        "message": "Orders processed successfully"
    }
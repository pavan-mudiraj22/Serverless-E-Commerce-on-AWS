import json
import os
import boto3
from datetime import datetime, timezone

dynamodb = boto3.resource("dynamodb")
orders = dynamodb.Table(os.environ["ORDERS_TABLE"])
events = boto3.client("events")
event_bus = os.environ["EVENT_BUS"]

def lambda_handler(event, context):
    for record in event.get("Records", []):
        message = json.loads(record["body"])
        order_id = message["orderId"]
        user_id = message["userId"]

        orders.update_item(
            Key={"orderId": order_id},
            UpdateExpression="SET #s = :s, processedAt = :t",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={
                ":s": "PROCESSED",
                ":t": datetime.now(timezone.utc).isoformat()
            }
        )

        events.put_events(
            Entries=[{
                "EventBusName": event_bus,
                "Source": "shopnova.orders",
                "DetailType": "OrderProcessed",
                "Detail": json.dumps({
                    "orderId": order_id,
                    "userId": user_id
                })
            }]
        )

    return {"statusCode": 200}

import json
from datetime import datetime, timezone


def lambda_handler(event, context):

    print("=" * 60)
    print("SHOPNOVA - ORDER PROCESSED EVENT")
    print("=" * 60)

    print(
        json.dumps(
            event,
            indent=2,
            default=str
        )
    )

    # EventBridge detail
    detail = event.get("detail", {})

    order_id = detail.get("orderId")
    user_id = detail.get("userId")

    print(f"Order ID : {order_id}")
    print(f"User ID  : {user_id}")
    print(
        f"Processed At : "
        f"{datetime.now(timezone.utc).isoformat()}"
    )

    print("=" * 60)

    return {
        "statusCode": 200,
        "message": "Order processed event logged successfully"
    }
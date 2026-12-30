
import os
import stripe

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")


def create_checkout_session(items, order_id):
    if not stripe.api_key:
        raise RuntimeError("Stripe test secret key is not configured")

    line_items = []

    for item in items:
        line_items.append({
            "price_data": {
                "currency": "usd",
                "product_data": {
                    "name": item["name"]
                },
                "unit_amount": round(item["price"] * 100)
            },
            "quantity": item["quantity"]
        })

    session = stripe.checkout.Session.create(
        mode="payment",
        line_items=line_items,
        success_url=(
            "http://127.0.0.1:5501/index.html?payment=success"
        ),
        cancel_url=(
            "http://127.0.0.1:5501/index.html?payment=cancelled"
        ),
        metadata={
            "order_id": str(order_id)
        }
    )

    return {
        "checkout_url": session.url,
        "session_id": session.id
    }


import os
import stripe

from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

# Load environment variables first
load_dotenv()

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
    Header,
    Request
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from backend.database import get_connection, create_tables
from backend.models import UserRegister, UserLogin, CartItemCreate
from backend.auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)
from backend.cart import add_to_cart, get_cart, remove_from_cart
from backend.payment import create_checkout_session


app = FastAPI(title="Secure E-Commerce Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()


# ==========================================
# DATABASE INITIALIZATION AND PRODUCT SEEDING
# ==========================================

@app.on_event("startup")
def startup():
    create_tables()

    connection = get_connection()

    sample_products = [
        (
            "Wireless Headphones",
            "Premium wireless noise cancelling headphones",
            49.99, 20, "electronics",
            "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Smart Watch",
            "Modern smartwatch with fitness features",
            79.99, 15, "electronics",
            "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Laptop Backpack",
            "Stylish and spacious everyday backpack",
            34.99, 25, "accessories",
            "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Bluetooth Speaker",
            "Portable wireless speaker with clear sound",
            39.99, 18, "electronics",
            "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Mechanical Keyboard",
            "Professional mechanical typing keyboard",
            59.99, 12, "electronics",
            "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Wireless Mouse",
            "Comfortable ergonomic wireless mouse",
            24.99, 30, "electronics",
            "https://images.unsplash.com/photo-1527814050087-3793815479db?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Classic Sneakers",
            "Comfortable everyday casual sneakers",
            54.99, 20, "fashion",
            "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Leather Handbag",
            "Elegant handbag for everyday use",
            69.99, 14, "fashion",
            "https://images.unsplash.com/photo-1584917865442-de89df76afd3?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Classic Sunglasses",
            "Modern sunglasses with timeless styling",
            29.99, 22, "accessories",
            "https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Premium Wrist Watch",
            "Minimal wristwatch for everyday styling",
            89.99, 10, "accessories",
            "https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Digital Camera",
            "Compact camera for photography enthusiasts",
            299.99, 8, "electronics",
            "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Modern Table Lamp",
            "Minimal decorative lamp for your workspace",
            44.99, 16, "home",
            "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Travel Duffel Bag",
            "Spacious travel bag for short trips",
            42.99, 19, "accessories",
            "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Minimal Desk Setup",
            "Modern desk inspiration for your workspace",
            119.99, 7, "home",
            "https://images.unsplash.com/photo-1494438639946-1ebd1d20bf85?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Wireless Earbuds",
            "Compact wireless earbuds for daily listening",
            35.99, 24, "electronics",
            "https://images.unsplash.com/photo-1606220945770-b5b6c2c55bf1?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Casual Fashion Outfit",
            "Modern casual outfit inspiration",
            64.99, 12, "fashion",
            "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Decorative Home Chair",
            "Contemporary chair for modern interiors",
            149.99, 6, "home",
            "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Portable Power Bank",
            "Portable charging solution for your devices",
            27.99, 28, "electronics",
            "https://images.unsplash.com/photo-1609592806596-b43bada0f4f5?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Fashion Shoulder Bag",
            "Stylish shoulder bag for daily essentials",
            48.99, 17, "fashion",
            "https://images.unsplash.com/photo-1590874103328-eac38a683ce7?w=700&auto=format&fit=crop&q=80"
        ),
        (
            "Modern Home Decor",
            "Elegant decorative accents for your home",
            32.99, 21, "home",
            "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?w=700&auto=format&fit=crop&q=80"
        )
    ]

    try:
        for product in sample_products:

            existing = connection.execute(
                "SELECT id FROM products WHERE name = ?",
                (product[0],)
            ).fetchone()

            if existing:
                connection.execute(
                    """UPDATE products
                       SET description = ?,
                           price = ?,
                           category = ?,
                           image_url = ?
                       WHERE id = ?""",
                    (
                        product[1],
                        product[2],
                        product[4],
                        product[5],
                        existing["id"]
                    )
                )

            else:
                connection.execute(
                    """INSERT INTO products
                       (name, description, price, stock, category, image_url)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    product
                )

        connection.commit()

    finally:
        connection.close()


# ==========================================
# JWT AUTHENTICATION
# ==========================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    user_id = decode_access_token(credentials.credentials)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    connection = get_connection()

    user = connection.execute(
        "SELECT id, name, email FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    connection.close()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return dict(user)


# ==========================================
# HOME
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Secure E-Commerce Engine API is running"
    }


# ==========================================
# USER REGISTRATION
# ==========================================

@app.post("/api/register")
def register(user: UserRegister):

    connection = get_connection()

    try:
        connection.execute(
            """INSERT INTO users (name, email, password)
               VALUES (?, ?, ?)""",
            (
                user.name.strip(),
                str(user.email).lower(),
                hash_password(user.password)
            )
        )

        connection.commit()

        return {
            "message": "Registration successful"
        }

    except Exception as error:

        if "UNIQUE constraint failed" in str(error):
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )

        raise

    finally:
        connection.close()


# ==========================================
# USER LOGIN
# ==========================================

@app.post("/api/login")
def login(user: UserLogin):

    connection = get_connection()

    account = connection.execute(
        "SELECT * FROM users WHERE email = ?",
        (str(user.email).lower(),)
    ).fetchone()

    connection.close()

    if not account or not verify_password(
        user.password,
        account["password"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    token = create_access_token(account["id"])

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": account["id"],
            "name": account["name"],
            "email": account["email"]
        }
    }


# ==========================================
# PRODUCTS
# ==========================================

@app.get("/api/products")
def get_products():

    connection = get_connection()

    products = connection.execute(
        "SELECT * FROM products ORDER BY id DESC"
    ).fetchall()

    connection.close()

    return [dict(product) for product in products]


# ==========================================
# ADD TO CART
# ==========================================

@app.post("/api/cart")
def add_cart_item(
    item: CartItemCreate,
    user=Depends(get_current_user)
):

    result = add_to_cart(
        user["id"],
        item.product_id,
        item.quantity
    )

    if "error" in result:
        raise HTTPException(
            status_code=400,
            detail=result["error"]
        )

    return result


# ==========================================
# VIEW CART
# ==========================================

@app.get("/api/cart")
def view_cart(user=Depends(get_current_user)):
    return get_cart(user["id"])


# ==========================================
# REMOVE FROM CART
# ==========================================

@app.delete("/api/cart/{product_id}")
def delete_cart_item(
    product_id: int,
    user=Depends(get_current_user)
):

    return remove_from_cart(
        user["id"],
        product_id
    )


# ==========================================
# CHECKOUT
# ==========================================

@app.post("/api/checkout")
def checkout(user=Depends(get_current_user)):

    if not stripe.api_key:
        raise HTTPException(
            status_code=503,
            detail="Stripe is not configured"
        )

    connection = get_connection()

    try:
        items = connection.execute(
            """SELECT products.id AS product_id,
                      products.name,
                      products.price,
                      products.stock,
                      cart_items.quantity
               FROM cart_items
               JOIN products
               ON products.id = cart_items.product_id
               WHERE cart_items.user_id = ?""",
            (user["id"],)
        ).fetchall()

        if not items:
            raise HTTPException(
                status_code=400,
                detail="Your shopping cart is empty"
            )

        for item in items:

            if item["quantity"] > item["stock"]:
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient stock for {item['name']}"
                )

        total = sum(
            item["price"] * item["quantity"]
            for item in items
        )

        cursor = connection.execute(
            """INSERT INTO orders
               (user_id, total, payment_status)
               VALUES (?, ?, 'pending')""",
            (user["id"], total)
        )

        order_id = cursor.lastrowid

        for item in items:

            connection.execute(
                """INSERT INTO order_items
                   (order_id, product_id, quantity, price)
                   VALUES (?, ?, ?, ?)""",
                (
                    order_id,
                    item["product_id"],
                    item["quantity"],
                    item["price"]
                )
            )

        connection.commit()

        try:
            session_data = create_checkout_session(
                [dict(item) for item in items],
                order_id
            )

            connection.execute(
                """UPDATE orders
                   SET payment_session_id = ?
                   WHERE id = ?""",
                (session_data["session_id"], order_id)
            )

            connection.commit()

        except Exception:
            connection.execute(
                "DELETE FROM order_items WHERE order_id = ?",
                (order_id,)
            )

            connection.execute(
                "DELETE FROM orders WHERE id = ?",
                (order_id,)
            )

            connection.commit()
            raise

        return {
            "order_id": order_id,
            "checkout_url": session_data["checkout_url"]
        }

    finally:
        connection.close()


# ==========================================
# STRIPE PAYMENT WEBHOOK
# ==========================================

@app.post("/api/payment/webhook")
async def payment_webhook(
    request: Request,
    stripe_signature: str = Header(
        None,
        alias="Stripe-Signature"
    )
):

    webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")

    if not webhook_secret or not stripe_signature:
        raise HTTPException(
            status_code=400,
            detail="Webhook configuration is missing"
        )

    payload = await request.body()

    try:
        event = stripe.Webhook.construct_event(
            payload,
            stripe_signature,
            webhook_secret
        )

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid webhook signature"
        )

    if event["type"] == "checkout.session.completed":

        session = event["data"]["object"]

        if session.get("payment_status") != "paid":
            return {
                "message": "Payment is not completed"
            }

        order_id = int(session["metadata"]["order_id"])

        connection = get_connection()

        try:
            connection.execute("BEGIN IMMEDIATE")

            order = connection.execute(
                "SELECT * FROM orders WHERE id = ?",
                (order_id,)
            ).fetchone()

            if not order:
                raise HTTPException(
                    status_code=404,
                    detail="Order not found"
                )

            if order["payment_session_id"] != session["id"]:
                raise HTTPException(
                    status_code=400,
                    detail="Payment session does not match order"
                )

            # Prevent duplicate inventory adjustment
            if order["payment_status"] == "pending":

                order_items = connection.execute(
                    """SELECT product_id, quantity
                       FROM order_items
                       WHERE order_id = ?""",
                    (order_id,)
                ).fetchall()

                # Check inventory before updating
                for item in order_items:

                    product = connection.execute(
                        "SELECT stock FROM products WHERE id = ?",
                        (item["product_id"],)
                    ).fetchone()

                    if (
                        not product
                        or product["stock"] < item["quantity"]
                    ):
                        connection.execute(
                            """UPDATE orders
                               SET payment_status = 'inventory_issue'
                               WHERE id = ?""",
                            (order_id,)
                        )

                        connection.commit()

                        return {
                            "message": "Payment received; inventory needs review"
                        }

                # Update inventory
                for item in order_items:

                    connection.execute(
                        """UPDATE products
                           SET stock = stock - ?
                           WHERE id = ?""",
                        (
                            item["quantity"],
                            item["product_id"]
                        )
                    )

                # Mark order as paid
                connection.execute(
                    """UPDATE orders
                       SET payment_status = 'paid'
                       WHERE id = ?""",
                    (order_id,)
                )

                # Clear user's cart
                connection.execute(
                    "DELETE FROM cart_items WHERE user_id = ?",
                    (order["user_id"],)
                )

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    return {
        "message": "Webhook processed"
    }


# ==========================================
# ORDER HISTORY
# ==========================================

@app.get("/api/orders")
def order_history(user=Depends(get_current_user)):

    connection = get_connection()

    orders = connection.execute(
        """SELECT * FROM orders
           WHERE user_id = ?
           ORDER BY created_at DESC""",
        (user["id"],)
    ).fetchall()

    connection.close()

    return [dict(order) for order in orders]

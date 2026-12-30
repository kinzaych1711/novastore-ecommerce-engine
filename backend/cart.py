
from backend.database import get_connection


def add_to_cart(user_id: int, product_id: int, quantity: int):
    connection = get_connection()
    cursor = connection.cursor()

    product = cursor.execute(
        "SELECT id, stock FROM products WHERE id = ?",
        (product_id,)
    ).fetchone()

    if not product:
        connection.close()
        return {"error": "Product not found"}

    if quantity <= 0 or quantity > product["stock"]:
        connection.close()
        return {"error": "Requested quantity is unavailable"}

    existing = cursor.execute(
        """SELECT quantity FROM cart_items
           WHERE user_id = ? AND product_id = ?""",
        (user_id, product_id)
    ).fetchone()

    if existing:
        new_quantity = existing["quantity"] + quantity

        if new_quantity > product["stock"]:
            connection.close()
            return {"error": "Not enough stock available"}

        cursor.execute(
            """UPDATE cart_items SET quantity = ?
               WHERE user_id = ? AND product_id = ?""",
            (new_quantity, user_id, product_id)
        )
    else:
        cursor.execute(
            """INSERT INTO cart_items
               (user_id, product_id, quantity)
               VALUES (?, ?, ?)""",
            (user_id, product_id, quantity)
        )

    connection.commit()
    connection.close()

    return {"message": "Product added to cart"}


def get_cart(user_id: int):
    connection = get_connection()

    items = connection.execute(
        """SELECT products.id, products.name, products.price,
                  products.stock, cart_items.quantity
           FROM cart_items
           JOIN products ON products.id = cart_items.product_id
           WHERE cart_items.user_id = ?""",
        (user_id,)
    ).fetchall()

    connection.close()

    cart = [dict(item) for item in items]
    total = sum(item["price"] * item["quantity"] for item in cart)

    return {
        "items": cart,
        "total": round(total, 2)
    }


def remove_from_cart(user_id: int, product_id: int):
    connection = get_connection()

    cursor = connection.execute(
        """DELETE FROM cart_items
           WHERE user_id = ? AND product_id = ?""",
        (user_id, product_id)
    )

    connection.commit()
    removed = cursor.rowcount > 0
    connection.close()

    return {"message": "Removed" if removed else "Item not found"}

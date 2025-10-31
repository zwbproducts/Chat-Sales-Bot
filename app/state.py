import reflex as rx
from typing import TypedDict, Literal
import asyncio
import time


class Message(TypedDict):
    """A chat message."""

    sender: Literal["user", "bot"]
    text: str
    timestamp: str


class Product(TypedDict):
    """A product in the e-commerce store."""

    name: str
    description: str
    price: float
    image: str
    stock: int
    category: str


class CartItem(Product):
    """An item in the shopping cart."""

    quantity: int


class Order(TypedDict):
    """An order placed by a user."""

    order_id: str
    items: list[CartItem]
    total: float
    shipping_address: str
    payment_method: str
    timestamp: str
    status: Literal["Processing", "Shipped", "Delivered"]


CheckoutStage = Literal[
    "not_started", "awaiting_address", "awaiting_payment", "awaiting_confirmation"
]


class ChatState(rx.State):
    """Manages the chat state and logic."""

    messages: list[Message] = []
    is_typing: bool = False
    current_products_shown: list[str] = []
    detailed_product: Product | None = None
    cart: list[CartItem] = []
    show_cart: bool = False
    checkout_stage: CheckoutStage = "not_started"
    shipping_address: str = ""
    payment_method: str = ""
    orders: list[Order] = []
    products: list[Product] = [
        {
            "name": "Smartwatch Pro",
            "description": "The most advanced smartwatch with health tracking and seamless connectivity.",
            "price": 299.99,
            "image": "/placeholder.svg",
            "stock": 25,
            "category": "Electronics",
        },
        {
            "name": "Wireless Earbuds",
            "description": "Crystal clear sound with a comfortable, secure fit for all-day listening.",
            "price": 129.99,
            "image": "/placeholder.svg",
            "stock": 50,
            "category": "Audio",
        },
        {
            "name": "Gaming Laptop",
            "description": "High-performance gaming laptop for the ultimate gaming experience.",
            "price": 1499.99,
            "image": "/placeholder.svg",
            "stock": 10,
            "category": "Computers",
        },
        {
            "name": "Mechanical Keyboard",
            "description": "Tactile and responsive mechanical keyboard for typing and gaming.",
            "price": 89.99,
            "image": "/placeholder.svg",
            "stock": 30,
            "category": "Accessories",
        },
    ]

    @rx.var
    def has_messages(self) -> bool:
        return len(self.messages) > 0

    @rx.var
    def cart_total(self) -> float:
        """The total price of items in the cart."""
        return sum((item["price"] * item["quantity"] for item in self.cart))

    @rx.var
    def cart_item_count(self) -> int:
        """The total number of items in the cart."""
        return sum((item["quantity"] for item in self.cart))

    @rx.var
    def cart_items(self) -> list[CartItem]:
        """Returns the cart items sorted by name."""
        return sorted(self.cart, key=lambda item: item["name"])

    @rx.event
    async def send_message(self, form_data: dict):
        """Send a message from the user and get a bot response."""
        user_message_text = form_data.get("message", "").strip()
        if not user_message_text:
            return
        self.messages.append(
            {
                "sender": "user",
                "text": user_message_text,
                "timestamp": time.strftime("%I:%M %p"),
            }
        )
        yield
        self.is_typing = True
        yield
        await asyncio.sleep(1.5)
        bot_response = self._get_bot_response(user_message_text)
        self.messages.append(
            {
                "sender": "bot",
                "text": bot_response,
                "timestamp": time.strftime("%I:%M %p"),
            }
        )
        self.is_typing = False
        yield

    def _handle_checkout(self, user_text: str) -> str:
        """Handles the conversation during the checkout process."""
        if self.checkout_stage == "awaiting_address":
            self.shipping_address = user_text
            self.checkout_stage = "awaiting_payment"
            return "Thank you. What payment method would you like to use? (Credit Card, PayPal, etc.)"
        if self.checkout_stage == "awaiting_payment":
            self.payment_method = user_text
            self.checkout_stage = "awaiting_confirmation"
            return f"Great. Your order will be shipped to {self.shipping_address} and paid with {self.payment_method}. Total is ${self.cart_total:.2f}. Is that correct? (yes/no)"
        if self.checkout_stage == "awaiting_confirmation":
            if "yes" in user_text.lower():
                order_id = f"ORD-{int(time.time())}-{len(self.orders) + 1}"
                new_order: Order = {
                    "order_id": order_id,
                    "items": self.cart,
                    "total": self.cart_total,
                    "shipping_address": self.shipping_address,
                    "payment_method": self.payment_method,
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "status": "Processing",
                }
                self.orders.append(new_order)
                self.cart = []
                self.checkout_stage = "not_started"
                return f"Your order has been placed! Your order number is {order_id}. Thank you for shopping with us!"
            else:
                self.checkout_stage = "not_started"
                return "Checkout cancelled. Let me know if there's anything else I can help you with."
        return ""

    def _get_bot_response(self, user_text: str) -> str:
        """Generates a response from the bot based on user input."""
        lower_text = user_text.lower()
        if self.checkout_stage != "not_started":
            return self._handle_checkout(lower_text)
        if "hello" in lower_text or "hi" in lower_text:
            return "Hello! How can I help you today? You can ask me to browse products, search for items, or tell me what you're looking for."
        if "browse" in lower_text or (
            "show" in lower_text and "products" in lower_text
        ):
            self.current_products_shown = [p["name"] for p in self.products]
            return "Here are some of our top products. Let me know if you'd like to see more details on any of them!"
        if (
            "cart" in lower_text
            and ("view" in lower_text or "show" in lower_text)
            or "show my cart" in lower_text
        ):
            if not self.cart:
                return "Your shopping cart is currently empty."
            self.show_cart = True
            cart_summary = """Here's what's in your cart:
"""
            for item in self.cart_items:
                cart_summary += f"- {item['name']} (x{item['quantity']})\n"
            cart_summary += f"\nTotal: ${self.cart_total:.2f}"
            return cart_summary
        if "checkout" in lower_text:
            if not self.cart:
                return (
                    "Your cart is empty. Please add some products before checking out."
                )
            self.checkout_stage = "awaiting_address"
            return "Let's start the checkout process. What is your shipping address?"
        if "show my orders" in lower_text or "order history" in lower_text:
            if not self.orders:
                return "You have no past orders."
            orders_summary = """Here is your order history:

"""
            for order in self.orders:
                orders_summary += f"Order ID: {order['order_id']}\n"
                orders_summary += f"Date: {order['timestamp']}\n"
                orders_summary += f"Total: ${order['total']:.2f}\n"
                orders_summary += f"Status: {order['status']}\n---\n"
            return orders_summary
        found_products = []
        for product in self.products:
            if (
                product["category"].lower() in lower_text
                or product["name"].lower() in lower_text
            ):
                found_products.append(product)
        if len(found_products) == 1:
            self.current_products_shown = [p["name"] for p in found_products]
            return f"Here is the {found_products[0]['name']}. You can add it to your cart or view details."
        if found_products:
            self.current_products_shown = [p["name"] for p in found_products]
            return f"I found these products for you:"
        return f"I'm sorry, I'm not sure how to help with that. You can ask me to 'show products' or ask about categories like 'Electronics' or 'Audio'."

    @rx.event
    async def show_product_details(self, product_name: str):
        """Shows the details for a specific product."""
        for product in self.products:
            if product["name"] == product_name:
                self.detailed_product = product
                break
        yield

    @rx.event
    def add_to_cart_from_chat(self, product_name: str):
        """Adds a product to the cart from a chat interaction."""
        for item in self.cart:
            if item["name"] == product_name:
                item["quantity"] += 1
                self.messages.append(
                    {
                        "sender": "bot",
                        "text": f"Increased {product_name} quantity to {item['quantity']}!",
                        "timestamp": time.strftime("%I:%M %p"),
                    }
                )
                return
        for product in self.products:
            if product["name"] == product_name:
                new_item: CartItem = {**product, "quantity": 1}
                self.cart.append(new_item)
                self.messages.append(
                    {
                        "sender": "bot",
                        "text": f"Added {product['name']} to your cart!",
                        "timestamp": time.strftime("%I:%M %p"),
                    }
                )
                return

    @rx.event
    def update_cart_quantity(self, product_name: str, change: int):
        """Updates the quantity of a product in the cart."""
        for i, item in enumerate(self.cart):
            if item["name"] == product_name:
                new_quantity = item["quantity"] + change
                if new_quantity > 0:
                    self.cart[i]["quantity"] = new_quantity
                else:
                    self.cart.pop(i)
                return
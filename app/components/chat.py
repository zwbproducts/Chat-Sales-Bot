import reflex as rx
from app.state import ChatState, Message, Product


def message_bubble(message: Message) -> rx.Component:
    """A component to display a single message bubble."""
    is_user = message["sender"] == "user"
    bubble_style = rx.cond(
        is_user,
        "bg-purple-600 text-white self-end rounded-l-2xl rounded-tr-2xl shadow-md",
        "bg-gray-200 text-gray-800 self-start rounded-r-2xl rounded-tl-2xl shadow-sm",
    )
    return rx.el.div(
        rx.el.div(message["text"], class_name="px-4 py-3"),
        rx.el.div(
            message["timestamp"], class_name="text-xs px-4 pb-2 opacity-70 text-right"
        ),
        class_name=f"max-w-md w-fit {bubble_style}",
    )


def typing_indicator() -> rx.Component:
    """A component to show a typing indicator."""
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                class_name="w-2 h-2 bg-gray-400 rounded-full animate-bounce",
                style={"animation-delay": "0s"},
            ),
            rx.el.div(
                class_name="w-2 h-2 bg-gray-400 rounded-full animate-bounce",
                style={"animation-delay": "0.1s"},
            ),
            rx.el.div(
                class_name="w-2 h-2 bg-gray-400 rounded-full animate-bounce",
                style={"animation-delay": "0.2s"},
            ),
            class_name="flex items-center space-x-1 p-3 bg-gray-200 rounded-r-2xl rounded-tl-2xl shadow-sm",
        ),
        class_name="self-start",
    )


def product_card(product: Product) -> rx.Component:
    """A card to display a product within the chat."""
    return rx.el.div(
        rx.image(
            src=product["image"], class_name="w-full h-32 object-cover rounded-t-lg"
        ),
        rx.el.div(
            rx.el.h3(product["name"], class_name="font-bold"),
            rx.el.p(
                f"${product['price']:.2f}", class_name="text-purple-600 font-semibold"
            ),
            rx.el.p(product["description"], class_name="text-sm text-gray-600 mt-1"),
            class_name="p-3",
        ),
        rx.el.div(
            rx.el.button(
                "View Details",
                on_click=lambda: ChatState.show_product_details(product["name"]),
                class_name="text-sm text-purple-600 hover:underline",
            ),
            rx.el.button(
                rx.icon("shopping-cart", class_name="mr-2 h-4 w-4"),
                "Add to Cart",
                on_click=lambda: ChatState.add_to_cart_from_chat(product["name"]),
                class_name="flex items-center bg-purple-600 text-white text-sm px-3 py-1 rounded-full hover:bg-purple-700 transition-colors",
            ),
            class_name="flex justify-between items-center p-3 border-t border-gray-100",
        ),
        class_name="bg-white rounded-lg shadow-md border border-gray-200 max-w-xs",
    )


def product_grid(product_names: list[str]) -> rx.Component:
    """A grid to display multiple products."""
    return rx.el.div(
        rx.foreach(
            product_names,
            lambda name: rx.el.div(
                rx.foreach(
                    ChatState.products,
                    lambda p: rx.cond(
                        p["name"] == name, product_card(p), rx.fragment()
                    ),
                )
            ),
        ),
        class_name="grid grid-cols-1 sm:grid-cols-2 gap-4 p-2 self-start",
    )


def chat_area() -> rx.Component:
    """The main chat area where messages are displayed."""
    return rx.el.div(
        rx.el.div(
            rx.foreach(ChatState.messages, message_bubble),
            rx.cond(
                ChatState.current_products_shown.length() > 0,
                product_grid(ChatState.current_products_shown),
                rx.fragment(),
            ),
            rx.cond(ChatState.is_typing, typing_indicator(), rx.fragment()),
            id="chat-messages",
            class_name="flex flex-col gap-4 p-4 md:p-6",
        ),
        class_name="flex-grow overflow-y-auto",
    )


def message_input() -> rx.Component:
    """The input field for typing and sending messages."""
    return rx.el.form(
        rx.el.div(
            rx.el.input(
                placeholder="Type a message...",
                name="message",
                class_name="flex-grow bg-transparent focus:outline-none placeholder-gray-500",
            ),
            rx.el.button(
                rx.icon("send", class_name="text-white"),
                type="submit",
                class_name="bg-purple-600 p-3 rounded-full hover:bg-purple-700 transition-colors shadow-md hover:shadow-lg",
            ),
            class_name="flex items-center bg-white rounded-full px-4 py-1 border border-gray-200 shadow-sm",
        ),
        on_submit=ChatState.send_message,
        reset_on_submit=True,
        class_name="p-4 bg-gray-100 border-t border-gray-200",
    )
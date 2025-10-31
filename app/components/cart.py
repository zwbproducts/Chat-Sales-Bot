import reflex as rx
from app.state import ChatState


def cart_item(product: dict, index: int) -> rx.Component:
    """Component for a single item in the cart."""
    return rx.el.div(
        rx.image(src=product["image"], class_name="w-16 h-16 object-cover rounded-md"),
        rx.el.div(
            rx.el.h4(product["name"], class_name="font-semibold"),
            rx.el.p(f"${product['price']:.2f}", class_name="text-gray-600"),
            class_name="flex-grow ml-4",
        ),
        rx.el.div(
            rx.el.div(
                rx.el.button(
                    "-",
                    on_click=lambda: ChatState.update_cart_quantity(
                        product["name"], -1
                    ),
                    class_name="px-2 py-1 bg-gray-200 rounded-l-md hover:bg-gray-300",
                ),
                rx.el.span(product["quantity"], class_name="px-3 py-1 bg-gray-100"),
                rx.el.button(
                    "+",
                    on_click=lambda: ChatState.update_cart_quantity(product["name"], 1),
                    class_name="px-2 py-1 bg-gray-200 rounded-r-md hover:bg-gray-300",
                ),
                class_name="flex items-center",
            )
        ),
        class_name="flex items-center p-2 border-b",
    )


def cart_modal() -> rx.Component:
    """A modal to display the shopping cart."""
    return rx.cond(
        ChatState.show_cart,
        rx.el.div(
            rx.el.div(
                rx.el.div(
                    rx.el.h3("Shopping Cart", class_name="text-xl font-bold"),
                    rx.el.button(
                        rx.icon("x", class_name="w-6 h-6"),
                        on_click=ChatState.set_show_cart(False),
                        class_name="text-gray-500 hover:text-gray-800",
                    ),
                    class_name="flex justify-between items-center p-4 border-b",
                ),
                rx.cond(
                    ChatState.cart_item_count > 0,
                    rx.el.div(
                        rx.foreach(ChatState.cart_items, cart_item),
                        class_name="p-4 flex-grow overflow-y-auto",
                    ),
                    rx.el.div(
                        rx.el.p(
                            "Your cart is empty.",
                            class_name="text-center text-gray-500 p-8",
                        ),
                        class_name="p-4 flex-grow",
                    ),
                ),
                rx.el.div(
                    rx.el.div(
                        rx.el.span("Total:", class_name="font-bold text-lg"),
                        rx.el.span(
                            f"${ChatState.cart_total:.2f}",
                            class_name="font-bold text-lg",
                        ),
                        class_name="flex justify-between p-4",
                    ),
                    rx.el.button(
                        "Checkout",
                        class_name="w-full bg-purple-600 text-white py-3 rounded-b-lg hover:bg-purple-700 font-bold",
                    ),
                    class_name="border-t mt-auto",
                ),
                class_name="bg-white rounded-lg shadow-xl w-full max-w-md h-[70vh] flex flex-col",
            ),
            on_click=ChatState.set_show_cart(False),
            class_name="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50",
        ),
    )
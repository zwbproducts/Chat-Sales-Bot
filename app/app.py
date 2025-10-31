import reflex as rx
from app.components.chat import chat_area, message_input
from app.state import ChatState
from app.components.cart import cart_modal


def header() -> rx.Component:
    """The header component for the chat app."""
    return rx.el.header(
        rx.el.div(
            rx.el.div(
                rx.image(
                    src="https://api.dicebear.com/9.x/initials/svg?seed=AI%20Salesman",
                    class_name="w-12 h-12 rounded-full border-2 border-white shadow-md",
                ),
                rx.el.div(
                    rx.el.h2("AI Salesman", class_name="text-lg font-bold"),
                    rx.el.p(
                        rx.cond(ChatState.is_typing, "typing...", "Online"),
                        class_name="text-sm text-purple-200",
                    ),
                    class_name="ml-4",
                ),
                class_name="flex items-center",
            ),
            rx.el.div(
                rx.el.div(
                    rx.icon(
                        "shopping-cart",
                        class_name="cursor-pointer hover:text-purple-200",
                        on_click=ChatState.set_show_cart(True),
                    ),
                    rx.cond(
                        ChatState.cart_item_count > 0,
                        rx.el.span(
                            ChatState.cart_item_count,
                            class_name="absolute -top-2 -right-2 bg-red-500 text-white text-xs font-bold rounded-full h-5 w-5 flex items-center justify-center",
                        ),
                        rx.fragment(),
                    ),
                    class_name="relative",
                ),
                class_name="flex items-center space-x-4",
            ),
            class_name="flex items-center justify-between p-4 text-white",
        ),
        class_name="bg-purple-600 shadow-lg",
        style={"box-shadow": "0px 4px 8px rgba(0,0,0,0.15)"},
    )


def empty_chat_placeholder() -> rx.Component:
    """A placeholder shown when there are no messages."""
    return rx.el.div(
        rx.icon("message-circle", class_name="w-24 h-24 text-gray-300 mb-4"),
        rx.el.h2(
            "Start a Conversation",
            class_name="text-2xl font-semibold text-gray-500 mb-2",
        ),
        rx.el.p(
            "Ask about our products, and I'll help you find what you need.",
            class_name="text-gray-400 text-center max-w-sm",
        ),
        class_name="flex flex-col items-center justify-center flex-grow h-full text-center",
    )


def index() -> rx.Component:
    """The main page of the chat application."""
    return rx.el.main(
        rx.el.div(
            header(),
            rx.el.div(
                rx.cond(ChatState.has_messages, chat_area(), empty_chat_placeholder()),
                id="chat-container",
                class_name="flex-grow flex flex-col overflow-hidden bg-gray-50",
            ),
            message_input(),
            cart_modal(),
            class_name="flex flex-col h-screen max-w-2xl mx-auto bg-white shadow-2xl rounded-lg overflow-hidden border border-gray-200",
            style={"box-shadow": "0px 8px 16px rgba(0,0,0,0.2)"},
        ),
        class_name="font-['Montserrat'] bg-gray-100",
    )


app = rx.App(
    theme=rx.theme(appearance="light"),
    head_components=[
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""),
        rx.el.link(
            href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;700&display=swap",
            rel="stylesheet",
        ),
    ],
)
app.add_page(index)
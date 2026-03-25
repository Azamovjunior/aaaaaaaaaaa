from aiogram import Router

from .start import router as start_router
from .registration import router as registration_router
from .courses import router as courses_router
from .ai_chat import router as ai_chat_router
from .admin import router as admin_router
from .chat_bridge import router as chat_bridge_router

__all__ = [
    "start_router",
    "registration_router",
    "courses_router",
    "ai_chat_router",
    "admin_router",
    "chat_bridge_router",
]

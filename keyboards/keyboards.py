from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
)
from config import CHANNEL_LINK


# ── Main menus ────────────────────────────────────────────────────────────────

def main_menu_keyboard(is_approved: bool = False) -> ReplyKeyboardMarkup:
    buttons = [
        [KeyboardButton(text="📚 Kurslar"), KeyboardButton(text="🤖 AI bilan suhbat")],
        [KeyboardButton(text="ℹ️ Akademiya haqida")],
    ]
    if not is_approved:
        buttons.insert(0, [KeyboardButton(text="📝 Ro'yxatdan o'tish")])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)


def contact_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def remove_keyboard() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()


# ── Admin keyboards ───────────────────────────────────────────────────────────

def admin_main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Arizalar"), KeyboardButton(text="👥 Foydalanuvchilar")],
            [KeyboardButton(text="📊 Statistika"), KeyboardButton(text="🔙 Orqaga")],
        ],
        resize_keyboard=True,
    )


def application_review_keyboard(app_id: int, user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Qabul qilish", callback_data=f"approve:{app_id}:{user_id}"),
            InlineKeyboardButton(text="❌ Rad etish", callback_data=f"reject:{app_id}:{user_id}"),
        ],
        [
            InlineKeyboardButton(text="💬 Suhbatni boshlash", callback_data=f"start_chat:{user_id}"),
        ]
    ])


def channel_join_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 Kanalga qo'shilish", url=CHANNEL_LINK)]
    ])


def end_chat_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔚 Suhbatni tugatish", callback_data="end_chat")]
    ])


# ── Course keyboards ──────────────────────────────────────────────────────────

def courses_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💻 Frontend Development", callback_data="course:frontend")],
        [InlineKeyboardButton(text="🎨 Grafik Dizayn (Canva, Figma)", callback_data="course:design")],
        [InlineKeyboardButton(text="🌐 Wix sayt yaratish", callback_data="course:wix")],
        [InlineKeyboardButton(text="🤖 Telegram Bot yaratish", callback_data="course:tgbot")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="course:back")],
    ])


def back_to_courses_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Kurslarga qaytish", callback_data="course:list")],
        [InlineKeyboardButton(text="📝 Ro'yxatdan o'tish", callback_data="register_now")],
    ])


# ── AI Chat keyboards ─────────────────────────────────────────────────────────

def stop_ai_chat_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🛑 AI suhbatni tugatish")]],
        resize_keyboard=True,
    )

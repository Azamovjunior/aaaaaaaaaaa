import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext

from config import ADMIN_IDS, ACADEMY_NAME, ACADEMY_OWNER
from database import upsert_user, get_user
from keyboards import main_menu_keyboard, admin_main_keyboard

router = Router()
logger = logging.getLogger(__name__)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()

    user = message.from_user
    upsert_user(user.id, user.username, user.full_name)
    db_user = get_user(user.id)
    is_approved = db_user.get("is_approved", 0) == 1

    is_admin = user.id in ADMIN_IDS

    welcome_text = (
        f"👋 Assalomu alaykum, <b>{user.first_name}</b>!\n\n"
        f"🎓 <b>{ACADEMY_NAME}</b>ga xush kelibsiz!\n"
        f"👨‍💼 <i>{ACADEMY_OWNER} tomonidan yaratilgan</i>\n\n"
        f"Bu yerda siz quyidagilarni topasiz:\n"
        f"• 💻 Frontend Development\n"
        f"• 🎨 Grafik Dizayn (Canva, Figma)\n"
        f"• 🌐 Wix sayt yaratish\n"
        f"• 🤖 Telegram Bot yaratish\n\n"
        f"Boshlash uchun quyidagi tugmalardan foydalaning! 👇"
    )

    if is_admin:
        await message.answer(
            f"👑 <b>Admin paneliga xush kelibsiz!</b>\n\n{welcome_text}",
            reply_markup=admin_main_keyboard(),
            parse_mode="HTML"
        )
    else:
        await message.answer(
            welcome_text,
            reply_markup=main_menu_keyboard(is_approved=is_approved),
            parse_mode="HTML"
        )


@router.message(Command("help"))
async def cmd_help(message: Message):
    text = (
        "📌 <b>Yordam</b>\n\n"
        "Quyidagi buyruqlardan foydalanishingiz mumkin:\n\n"
        "/start — Botni qayta ishga tushirish\n"
        "/help — Yordam\n"
        "/ai — AI bilan suhbat boshlash\n\n"
        f"🎓 <b>{ACADEMY_NAME}</b>\n"
        f"👨‍💼 <i>{ACADEMY_OWNER} tomonidan yaratilgan</i>"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "ℹ️ Akademiya haqida")
async def about_academy(message: Message):
    text = (
        f"🎓 <b>{ACADEMY_NAME} haqida</b>\n\n"
        f"👨‍💼 <b>Ta'sischisi:</b> {ACADEMY_OWNER}\n\n"
        f"🏫 Azamov Academy — bu yoshlarga zamonaviy IT bilimlarini beruvchi o'quv markazi.\n\n"
        f"📚 <b>Bizning kurslar:</b>\n"
        f"• 💻 Frontend Development (HTML, CSS, JS, React)\n"
        f"• 🎨 Grafik Dizayn (Canva, Figma)\n"
        f"• 🌐 Wix sayt yaratish\n"
        f"• 🤖 Telegram Bot yaratish (Python)\n\n"
        f"✨ <b>Nima uchun biz?</b>\n"
        f"• Professional o'qituvchilar\n"
        f"• Amaliy loyihalar\n"
        f"• Sertifikat beriladi\n"
        f"• Do'stona muhit\n\n"
        f"💪 Kelajagingizni bugun boshqaring!"
    )
    await message.answer(text, parse_mode="HTML")

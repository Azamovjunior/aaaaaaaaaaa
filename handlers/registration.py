import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from config import ADMIN_IDS
from database import upsert_user, get_user, create_application
from keyboards import (
    remove_keyboard, contact_keyboard, main_menu_keyboard,
    application_review_keyboard
)
from utils.states import RegistrationStates

router = Router()
logger = logging.getLogger(__name__)


@router.message(F.text == "📝 Ro'yxatdan o'tish")
@router.callback_query(F.data == "register_now")
async def start_registration(event: Message | CallbackQuery, state: FSMContext):
    msg = event.message if isinstance(event, CallbackQuery) else event
    user = event.from_user

    upsert_user(user.id, user.username, user.full_name)
    db_user = get_user(user.id)

    if db_user and db_user.get("is_approved"):
        await msg.answer(
            "✅ Siz allaqachon ro'yxatdan o'tgansiz va qabul qilingansiz!",
            reply_markup=main_menu_keyboard(is_approved=True)
        )
        if isinstance(event, CallbackQuery):
            await event.answer()
        return

    await state.set_state(RegistrationStates.waiting_name)
    await msg.answer(
        "📝 <b>Ro'yxatdan o'tish</b>\n\n"
        "Ismingizni kiriting (To'liq ism):",
        parse_mode="HTML",
        reply_markup=remove_keyboard()
    )
    if isinstance(event, CallbackQuery):
        await event.answer()


@router.message(RegistrationStates.waiting_name)
async def process_name(message: Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2 or len(name) > 50:
        await message.answer("❌ Iltimos, to'g'ri ism kiriting (2-50 belgi):")
        return

    await state.update_data(name=name)
    await state.set_state(RegistrationStates.waiting_age)
    await message.answer(
        f"✅ Ism: <b>{name}</b>\n\n"
        "🎂 Yoshingizni kiriting (masalan: 18):",
        parse_mode="HTML"
    )


@router.message(RegistrationStates.waiting_age)
async def process_age(message: Message, state: FSMContext):
    age_text = message.text.strip()
    if not age_text.isdigit() or not (5 <= int(age_text) <= 80):
        await message.answer("❌ Iltimos, to'g'ri yosh kiriting (5-80 oralig'ida):")
        return

    await state.update_data(age=age_text)
    await state.set_state(RegistrationStates.waiting_phone)
    await message.answer(
        f"✅ Yosh: <b>{age_text}</b>\n\n"
        "📱 Telefon raqamingizni yuboring:",
        parse_mode="HTML",
        reply_markup=contact_keyboard()
    )


@router.message(RegistrationStates.waiting_phone, F.contact)
async def process_phone_contact(message: Message, state: FSMContext, bot: Bot):
    phone = message.contact.phone_number
    if not phone.startswith("+"):
        phone = "+" + phone
    await _finish_registration(message, state, bot, phone)


@router.message(RegistrationStates.waiting_phone, F.text)
async def process_phone_text(message: Message, state: FSMContext, bot: Bot):
    phone = message.text.strip()
    # Basic phone validation
    digits = phone.replace("+", "").replace(" ", "").replace("-", "")
    if not digits.isdigit() or not (9 <= len(digits) <= 15):
        await message.answer(
            "❌ Iltimos, to'g'ri telefon raqam kiriting yoki tugmani bosing:"
        )
        return
    await _finish_registration(message, state, bot, phone)


async def _finish_registration(message: Message, state: FSMContext, bot: Bot, phone: str):
    data = await state.get_data()
    name = data["name"]
    age = data["age"]
    user = message.from_user

    # Save to DB
    app_id = create_application(user.id, name, age, phone)
    await state.clear()

    # Notify user
    await message.answer(
        "✅ <b>Arizangiz qabul qilindi!</b>\n\n"
        f"👤 Ism: {name}\n"
        f"🎂 Yosh: {age}\n"
        f"📱 Telefon: {phone}\n\n"
        "⏳ Admin tekshirib, tez orada javob beradi.\n"
        "Sabr qiling, iltimos! 🙏",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(is_approved=False)
    )

    # Notify all admins
    admin_text = (
        f"🔔 <b>Yangi foydalanuvchi arizasi!</b>\n\n"
        f"👤 <b>Ism:</b> {name}\n"
        f"🎂 <b>Yosh:</b> {age}\n"
        f"📱 <b>Telefon:</b> {phone}\n"
        f"🆔 <b>ID:</b> <code>{user.id}</code>\n"
        f"👤 <b>Username:</b> @{user.username or 'yo\'q'}\n"
        f"📋 <b>Ariza #:</b> {app_id}"
    )

    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(
                admin_id,
                admin_text,
                parse_mode="HTML",
                reply_markup=application_review_keyboard(app_id, user.id)
            )
        except Exception as e:
            logger.error(f"Failed to notify admin {admin_id}: {e}")

import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Filter
from aiogram.fsm.context import FSMContext

from config import ADMIN_IDS, ACADEMY_NAME
from database import (
    get_user, set_user_approved, get_all_users, get_pending_applications,
    update_application_status, get_application,
    start_chat, end_chat_for_admin, get_active_chat_for_admin
)
from keyboards import (
    admin_main_keyboard, channel_join_keyboard,
    end_chat_keyboard, application_review_keyboard
)
from utils.states import AdminChatStates

router = Router()
logger = logging.getLogger(__name__)


class IsAdmin(Filter):
    async def __call__(self, event: Message | CallbackQuery) -> bool:
        return event.from_user.id in ADMIN_IDS


router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())


# ── Admin menu ────────────────────────────────────────────────────────────────

@router.message(F.text == "📋 Arizalar")
async def show_applications(message: Message):
    apps = get_pending_applications()
    if not apps:
        await message.answer("📭 Hozircha kutilayotgan arizalar yo'q.")
        return

    await message.answer(f"📋 <b>Kutilayotgan arizalar: {len(apps)} ta</b>", parse_mode="HTML")
    for app in apps:
        text = (
            f"📋 <b>Ariza #{app['id']}</b>\n\n"
            f"👤 <b>Ism:</b> {app['name']}\n"
            f"🎂 <b>Yosh:</b> {app['age']}\n"
            f"📱 <b>Telefon:</b> {app['phone']}\n"
            f"🆔 <b>ID:</b> <code>{app['telegram_id']}</code>"
        )
        await message.answer(
            text,
            parse_mode="HTML",
            reply_markup=application_review_keyboard(app["id"], app["telegram_id"])
        )


@router.message(F.text == "👥 Foydalanuvchilar")
async def show_users(message: Message):
    users = get_all_users()
    if not users:
        await message.answer("👥 Hozircha foydalanuvchilar yo'q.")
        return

    approved = [u for u in users if u["is_approved"]]
    pending = [u for u in users if not u["is_approved"]]

    text = (
        f"👥 <b>Foydalanuvchilar statistikasi</b>\n\n"
        f"✅ Qabul qilinganlar: <b>{len(approved)}</b>\n"
        f"⏳ Kutayotganlar: <b>{len(pending)}</b>\n"
        f"📊 Jami: <b>{len(users)}</b>\n\n"
    )

    if approved:
        text += "✅ <b>Qabul qilinganlar:</b>\n"
        for u in approved[:10]:
            username = u['username'] or 'yoq'
            text += f"• {u['full_name']} (@{username}) — <code>{u['telegram_id']}</code>\n"
        if len(approved) > 10:
            text += f"... va yana {len(approved) - 10} ta\n"

    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "📊 Statistika")
async def show_stats(message: Message):
    users = get_all_users()
    apps = get_pending_applications()

    text = (
        f"📊 <b>{ACADEMY_NAME} Statistikasi</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{len(users)}</b>\n"
        f"✅ Qabul qilinganlar: <b>{sum(1 for u in users if u['is_approved'])}</b>\n"
        f"⏳ Kutilayotgan arizalar: <b>{len(apps)}</b>\n"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "🔙 Orqaga")
async def back_to_main(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("🏠 Asosiy menyu", reply_markup=admin_main_keyboard())


# ── Approve / Reject callbacks ────────────────────────────────────────────────

@router.callback_query(F.data.startswith("approve:"))
async def approve_user(callback: CallbackQuery, bot: Bot):
    _, app_id, user_id = callback.data.split(":")
    app_id, user_id = int(app_id), int(user_id)

    update_application_status(app_id, "approved")
    set_user_approved(user_id, True)

    # Notify user
    try:
        await bot.send_message(
            user_id,
            "🎉 <b>Tabriklaymiz!</b>\n\n"
            f"Siz <b>{ACADEMY_NAME}</b>ga qabul qilindingiz! 🎊\n\n"
            "Endi kanalimizga qo'shiling va o'qishni boshlang! 👇",
            parse_mode="HTML",
            reply_markup=channel_join_keyboard()
        )
    except Exception as e:
        logger.error(f"Failed to notify user {user_id}: {e}")

    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(
        f"✅ Foydalanuvchi <code>{user_id}</code> qabul qilindi.",
        parse_mode="HTML"
    )
    await callback.answer("✅ Qabul qilindi!")


@router.callback_query(F.data.startswith("reject:"))
async def reject_user(callback: CallbackQuery, bot: Bot):
    _, app_id, user_id = callback.data.split(":")
    app_id, user_id = int(app_id), int(user_id)

    update_application_status(app_id, "rejected")

    # Notify user
    try:
        await bot.send_message(
            user_id,
            "❌ <b>Afsuski, arizangiz rad etildi.</b>\n\n"
            "Iltimos, qayta urinib ko'ring yoki biz bilan bog'laning.",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Failed to notify user {user_id}: {e}")

    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(
        f"❌ Foydalanuvchi <code>{user_id}</code> rad etildi.",
        parse_mode="HTML"
    )
    await callback.answer("❌ Rad etildi!")


# ── Admin Chat System ─────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("start_chat:"))
async def start_chat_with_user(callback: CallbackQuery, state: FSMContext, bot: Bot):
    _, user_id = callback.data.split(":")
    user_id = int(user_id)

    start_chat(callback.from_user.id, user_id)
    await state.set_state(AdminChatStates.chatting)
    await state.update_data(chat_user_id=user_id)

    await callback.message.answer(
        f"💬 <b>Suhbat boshlandi.</b>\n"
        f"🆔 Foydalanuvchi ID: <code>{user_id}</code>\n\n"
        "Xabar yozing. Suhbatni tugatish uchun tugmani bosing:",
        parse_mode="HTML",
        reply_markup=end_chat_keyboard()
    )

    # Notify user that admin started chat
    try:
        await bot.send_message(
            user_id,
            "💬 <b>Admin siz bilan suhbat boshladi!</b>\n"
            "Xabaringizni yozing. 👇",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Failed to notify user {user_id}: {e}")

    await callback.answer("💬 Suhbat boshlandi!")


@router.callback_query(F.data == "end_chat")
async def end_admin_chat(callback: CallbackQuery, state: FSMContext, bot: Bot):
    data = await state.get_data()
    user_id = data.get("chat_user_id")

    end_chat_for_admin(callback.from_user.id)
    await state.clear()

    await callback.message.answer(
        "🔚 Suhbat tugatildi.",
        reply_markup=admin_main_keyboard()
    )

    if user_id:
        try:
            await bot.send_message(
                user_id,
                "💬 Admin suhbatni tugatdi. Agar savollaringiz bo'lsa, qayta yozing."
            )
        except Exception as e:
            logger.error(f"Failed to notify user {user_id}: {e}")

    await callback.answer("🔚 Suhbat tugatildi.")


@router.message(AdminChatStates.chatting)
async def admin_chat_message(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    user_id = data.get("chat_user_id")

    if not user_id:
        await state.clear()
        await message.answer("❌ Suhbat sessiyasi topilmadi.", reply_markup=admin_main_keyboard())
        return

    try:
        await bot.send_message(
            user_id,
            f"👨‍💼 <b>Admin:</b>\n{message.text}",
            parse_mode="HTML"
        )
    except Exception as e:
        await message.answer(f"❌ Xabar yuborishda xatolik: {e}")

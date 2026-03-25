import logging
from aiogram import Router, F, Bot
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from config import ADMIN_IDS
from database import get_active_chat_for_user, get_active_chat_for_admin
from utils.states import AIChatStates, AdminChatStates

router = Router()
logger = logging.getLogger(__name__)


@router.message(F.text & ~F.text.startswith("/"))
async def user_reply_to_admin(message: Message, state: FSMContext, bot: Bot):
    """Bridge user messages to admin when an active chat session exists."""
    user_id = message.from_user.id

    # Skip if user is an admin
    if user_id in ADMIN_IDS:
        return

    # Skip if user is in AI chat or other states
    current_state = await state.get_state()
    if current_state in [AIChatStates.chatting]:
        return

    # Check if there's an active chat
    active_chat = get_active_chat_for_user(user_id)
    if not active_chat:
        return

    admin_id = active_chat["admin_id"]
    try:
        await bot.send_message(
            admin_id,
            f"👤 <b>Foydalanuvchi</b> (<code>{user_id}</code>):\n{message.text}",
            parse_mode="HTML"
        )
        # Acknowledge receipt
        await message.answer("✅ Xabaringiz adminga yuborildi.")
    except Exception as e:
        logger.error(f"Failed to forward user message to admin {admin_id}: {e}")
        await message.answer("❌ Xabar yuborishda xatolik yuz berdi.")

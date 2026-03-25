import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from keyboards import stop_ai_chat_keyboard, main_menu_keyboard
from utils.ai import ask_ai
from utils.states import AIChatStates
from database import get_user

router = Router()
logger = logging.getLogger(__name__)

# In-memory conversation history per user
_conversation_history: dict[int, list] = {}


@router.message(F.text == "🤖 AI bilan suhbat")
@router.message(Command("ai"))
async def start_ai_chat(message: Message, state: FSMContext):
    await state.set_state(AIChatStates.chatting)
    user_id = message.from_user.id
    _conversation_history[user_id] = []

    await message.answer(
        "🤖 <b>Azamov Academy AI yordamchisi</b>\n\n"
        "Salom! Men Azamov Academy sun'iy intellekt yordamchisiman. 👋\n\n"
        "Sizga quyidagi mavzularda yordam bera olaman:\n"
        "• 📚 Kurslar haqida ma'lumot\n"
        "• 💻 Frontend, Dizayn, Wix, Telegram Bot\n"
        "• 🎓 Akademiya haqida savollar\n"
        "• 💡 Umumiy IT savollari\n\n"
        "Savolingizni yozing! 👇\n"
        "<i>Suhbatni tugatish uchun tugmani bosing.</i>",
        parse_mode="HTML",
        reply_markup=stop_ai_chat_keyboard()
    )


@router.message(F.text == "🛑 AI suhbatni tugatish")
async def stop_ai_chat(message: Message, state: FSMContext):
    user_id = message.from_user.id
    db_user = get_user(user_id)
    is_approved = db_user.get("is_approved", 0) == 1 if db_user else False

    _conversation_history.pop(user_id, None)
    await state.clear()

    await message.answer(
        "✅ AI suhbat tugatildi. Asosiy menyuga qaytdingiz.",
        reply_markup=main_menu_keyboard(is_approved=is_approved)
    )


@router.message(AIChatStates.chatting)
async def handle_ai_message(message: Message, state: FSMContext, bot: Bot):
    user_id = message.from_user.id
    user_text = message.text

    if not user_text:
        await message.answer("Iltimos, matn xabar yuboring.")
        return

    # Show typing indicator
    await bot.send_chat_action(message.chat.id, "typing")

    history = _conversation_history.get(user_id, [])
    response = await ask_ai(user_text, history)

    # Update history
    history.append({"role": "user", "content": user_text})
    history.append({"role": "assistant", "content": response})
    # Keep last 20 messages
    _conversation_history[user_id] = history[-20:]

    await message.answer(
        f"🤖 {response}",
        reply_markup=stop_ai_chat_keyboard()
    )

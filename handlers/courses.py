import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from keyboards import courses_keyboard, back_to_courses_keyboard

router = Router()
logger = logging.getLogger(__name__)

COURSES = {
    "frontend": {
        "title": "💻 Frontend Development",
        "emoji": "💻",
        "description": (
            "<b>Frontend Development</b> kursi\n\n"
            "🎯 <b>Nima o'rganasiz?</b>\n"
            "• HTML5 — sahifa tuzilishi\n"
            "• CSS3 — dizayn va animatsiyalar\n"
            "• JavaScript — interaktivlik\n"
            "• React.js — zamonaviy framework\n\n"
            "⏱ <b>Davomiyligi:</b> 3-4 oy\n"
            "📊 <b>Daraja:</b> Boshlang'ich → Professional\n\n"
            "✅ Kursni tugatgach real loyihalar portfolio'ingizda bo'ladi!"
        )
    },
    "design": {
        "title": "🎨 Grafik Dizayn",
        "emoji": "🎨",
        "description": (
            "<b>Grafik Dizayn (Canva & Figma)</b> kursi\n\n"
            "🎯 <b>Nima o'rganasiz?</b>\n"
            "• Canva — tezkor professional dizayn\n"
            "• Figma — UI/UX prototiplash\n"
            "• Brend identifikatsiyasi\n"
            "• Social media uchun dizayn\n"
            "• Logo va banner yaratish\n\n"
            "⏱ <b>Davomiyligi:</b> 2-3 oy\n"
            "📊 <b>Daraja:</b> Boshlang'ich → O'rta\n\n"
            "✅ Freelance orqali pul ishlashni o'rganasiz!"
        )
    },
    "wix": {
        "title": "🌐 Wix sayt yaratish",
        "emoji": "🌐",
        "description": (
            "<b>Wix sayt yaratish</b> kursi\n\n"
            "🎯 <b>Nima o'rganasiz?</b>\n"
            "• Wix platformasi bilan ishlash\n"
            "• Professional saytlar yaratish\n"
            "• E-commerce (onlayn do'kon)\n"
            "• SEO optimizatsiya\n"
            "• Domen va hosting\n\n"
            "⏱ <b>Davomiyligi:</b> 1-2 oy\n"
            "📊 <b>Daraja:</b> Boshlang'ich\n\n"
            "✅ Kod yozmasdan professional sayt yarating!"
        )
    },
    "tgbot": {
        "title": "🤖 Telegram Bot yaratish",
        "emoji": "🤖",
        "description": (
            "<b>Telegram Bot yaratish</b> kursi\n\n"
            "🎯 <b>Nima o'rganasiz?</b>\n"
            "• Python dasturlash tili\n"
            "• aiogram framework\n"
            "• Ma'lumotlar bazasi (SQLite)\n"
            "• Bot deploy qilish\n"
            "• AI integratsiyasi\n\n"
            "⏱ <b>Davomiyligi:</b> 2-3 oy\n"
            "📊 <b>Daraja:</b> Boshlang'ich → O'rta\n\n"
            "✅ O'z biznesingiz uchun bot yarating!"
        )
    }
}


@router.message(F.text == "📚 Kurslar")
async def show_courses(message: Message):
    await message.answer(
        "📚 <b>Azamov Academy kurslari</b>\n\n"
        "Quyidagi kurslardan birini tanlang:",
        parse_mode="HTML",
        reply_markup=courses_keyboard()
    )


@router.callback_query(F.data == "course:list")
async def courses_list_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "📚 <b>Azamov Academy kurslari</b>\n\n"
        "Quyidagi kurslardan birini tanlang:",
        parse_mode="HTML",
        reply_markup=courses_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("course:"))
async def course_detail(callback: CallbackQuery):
    course_key = callback.data.split(":")[1]

    if course_key == "back":
        await callback.message.edit_text(
            "📚 <b>Azamov Academy kurslari</b>\n\n"
            "Quyidagi kurslardan birini tanlang:",
            parse_mode="HTML",
            reply_markup=courses_keyboard()
        )
        await callback.answer()
        return

    if course_key not in COURSES:
        await callback.answer("❌ Kurs topilmadi.")
        return

    course = COURSES[course_key]
    await callback.message.edit_text(
        course["description"],
        parse_mode="HTML",
        reply_markup=back_to_courses_keyboard()
    )
    await callback.answer()

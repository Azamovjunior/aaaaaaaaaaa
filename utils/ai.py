import logging
import aiohttp
from config import GROQ_API_KEY, GROQ_MODEL

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """
Sen Azamov Academy sun'iy intellekt yordamchisissan. Azamov Zarifjon tomonidan yaratilgan Azamov Academy nomidan muloqot qilasan.

Sening vazifang:
1. Azamov Academy haqida ma'lumot berish
2. Quyidagi kurslar haqida savollarni javoblash:
   - Frontend Development (HTML, CSS, JavaScript, React)
   - Grafik Dizayn (Canva, Figma)
   - Wix sayt yaratish
   - Telegram Bot yaratish (Python)
3. O'zbek tilida do'stona va professional muloqot qilish
4. O'quvchilarga rag'batlantiruvchi va foydali javoblar berish

MUHIM QOIDALAR:
- Hech qachon "Men Groq" yoki birorta API nomi demaysan
- Doim: "Men Azamov Academy sun'iy intellekt yordamchisiman" deb o'zingni taniting
- Azamov Academy kurslarini tavsiya qil
- Agar texnik savol bo'lsa, aniq va tushunarli javob ber
- Har doim O'zbek tilida javob ber
- Javoblar qisqa, aniq va foydali bo'lsin

Azamov Academy haqida ma'lumot:
- Ta'sischisi: Azamov Zarifjon
- Kurslar: Frontend, Grafik Dizayn, Wix, Telegram Bot
- Maqsad: Yoshlarni zamonaviy IT sohasida o'qitish
- Muhit: Do'stona va professional o'quv muhiti
"""


async def ask_ai(user_message: str, conversation_history: list = None) -> str:
    """Send a message to the AI and get a response."""
    if conversation_history is None:
        conversation_history = []

    messages = []

    # Add conversation history (last 10 messages to keep context)
    for msg in conversation_history[-10:]:
        messages.append(msg)

    # Add current message
    messages.append({"role": "user", "content": user_message})

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            *messages
        ],
        "max_tokens": 1024,
        "temperature": 0.7,
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=30),
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    error_text = await resp.text()
                    logger.error(f"AI API error {resp.status}: {error_text}")
                    return "Kechirasiz, hozir texnik muammo bor. Iltimos, keyinroq urinib ko'ring. 🙏"
    except Exception as e:
        logger.error(f"AI request failed: {e}")
        return "Kechirasiz, AI bilan bog'lanishda xatolik yuz berdi. Iltimos, keyinroq urinib ko'ring. 🙏"

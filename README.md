# 🎓 Azamov Academy Bot

**Azamov Zarifjon tomonidan yaratilgan Azamov Academy** uchun Telegram bot.

---

## 📦 Loyiha strukturasi

```
azamov_academy_bot/
├── main.py                  # Kirish nuqtasi
├── config.py                # Konfiguratsiya
├── requirements.txt
├── .env.example
├── database/
│   ├── __init__.py
│   └── db.py                # SQLite operatsiyalari
├── handlers/
│   ├── __init__.py
│   ├── start.py             # /start va umumiy handlerlar
│   ├── registration.py      # Ro'yxatdan o'tish (FSM)
│   ├── courses.py           # Kurslar ro'yxati
│   ├── ai_chat.py           # AI suhbat
│   ├── admin.py             # Admin panel
│   └── chat_bridge.py       # Foydalanuvchi ↔ Admin ko'prik
├── keyboards/
│   ├── __init__.py
│   └── keyboards.py         # Barcha tugmalar
└── utils/
    ├── __init__.py
    ├── states.py             # FSM holatlari
    └── ai.py                 # Groq AI integratsiyasi
```

---

## ⚙️ O'rnatish

### 1. Reponi klonlash

```bash
git clone https://github.com/yourusername/azamov-academy-bot.git
cd azamov-academy-bot
```

### 2. Virtual muhit yaratish

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Kutubxonalarni o'rnatish

```bash
pip install -r requirements.txt
```

### 4. `.env` faylini sozlash

```bash
cp .env.example .env
```

`.env` faylini oching va quyidagilarni to'ldiring:

```env
BOT_TOKEN=your_telegram_bot_token_here
ADMIN_IDS=your_telegram_id_here
GROQ_API_KEY=your_groq_api_key_here
CHANNEL_LINK=https://t.me/your_channel
CHANNEL_ID=@your_channel
```

#### 🔑 Tokenlarni qayerdan olish:

| Token | Qayerdan |
|-------|----------|
| `BOT_TOKEN` | [@BotFather](https://t.me/BotFather) → `/newbot` |
| `ADMIN_IDS` | [@userinfobot](https://t.me/userinfobot) yoki `/start` bosganda konsolda chiqadi |
| `GROQ_API_KEY` | [console.groq.com](https://console.groq.com) → API Keys |
| `CHANNEL_LINK` | Telegram kanalingiz linki |

### 5. Botni ishga tushirish

```bash
python main.py
```

---

## 🚀 Funksiyalar

| Funksiya | Tavsif |
|----------|--------|
| 📝 Ro'yxatdan o'tish | FSM orqali ism, yosh, telefon yig'ish |
| 👨‍💼 Admin panel | Arizalarni ko'rish, qabul/rad qilish |
| 💬 Admin chat | Admin ↔ Foydalanuvchi jonli suhbat |
| 🤖 AI yordamchi | Groq AI orqali o'zbek tilida javoblar |
| 📚 Kurslar | 4 kurs haqida batafsil ma'lumot |
| 📊 Statistika | Foydalanuvchilar va arizalar hisoboti |

---

## 🗄️ Ma'lumotlar bazasi

SQLite bazasida 3 jadval:

- **users** — Telegram foydalanuvchilari
- **applications** — Ro'yxatdan o'tish arizalari
- **active_chats** — Faol admin-user suhbatlar

---

## 📋 Talablar

- Python 3.11+
- aiogram 3.7+
- Groq API kalit (bepul)

---

## 🛠 Serverga deploy qilish (Linux VPS)

```bash
# Screen yoki tmux bilan
screen -S academy_bot
python main.py
# Ctrl+A, D — orqaga chiqish

# Yoki systemd service sifatida
sudo nano /etc/systemd/system/academy_bot.service
```

`academy_bot.service` misoli:
```ini
[Unit]
Description=Azamov Academy Telegram Bot
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/azamov-academy-bot
ExecStart=/home/ubuntu/azamov-academy-bot/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable academy_bot
sudo systemctl start academy_bot
sudo systemctl status academy_bot
```

---

## 👨‍💼 Muallif

**Azamov Zarifjon** — Azamov Academy ta'sischisi

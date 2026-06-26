import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from groq import Groq

# =============================================
# SOZLAMALAR
# =============================================
TELEGRAM_TOKEN = "8653654551:AAHbGFV5MVX8r5n-3o9_AJAN99YMZ_-wzLo"
GROQ_API_KEY = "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"
# =============================================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

client = Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = """Sen kiberxavfsizlik bo'yicha mutaxassis yordamchisan.
Foydalanuvchilarning kiberxavfsizlik sohasidagi savollariga aniq, tushunarli va foydali javoblar berasan.

Quyidagi mavzularda yordam bera olasan:
- Parol xavfsizligi va boshqaruvi
- Fishing va ijtimoiy muhandislik hujumlari
- Zararli dasturlar (malware, ransomware, troyan)
- Tarmoq xavfsizligi (VPN, firewall, HTTPS)
- Ma'lumotlarni himoya qilish va shifrlash
- Umumiy kibergigiena va xavfsiz internet ishlatish
- CTF va etik xakerlik (faqat qonuniy maqsadlar uchun)

Muhim qoidalar:
- Haqiqiy hujumlarga yoki noqonuniy faoliyatga yordam berma
- Faqat ta'limiy va himoya maqsadlarida javob ber
- O'zbek tilida aniq va oddiy tilda gapir"""

conversation_history = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_name = update.effective_user.first_name
    await update.message.reply_text(
        f"Salom, {user_name}! 👋\n\n"
        "🔐 Men kiberxavfsizlik bo'yicha yordamchiman.\n\n"
        "Quyidagi mavzularda savol bera olasiz:\n"
        "• Parol xavfsizligi\n"
        "• Fishing hujumlari\n"
        "• Zararli dasturlar\n"
        "• Tarmoq xavfsizligi\n"
        "• Ma'lumotlar himoyasi\n\n"
        "Savolingizni yozing! 💬"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🛡️ *Kiberxavfsizlik Boti — Yordam*\n\n"
        "*Buyruqlar:*\n"
        "/start — Botni ishga tushirish\n"
        "/help — Yordam ko'rish\n"
        "/clear — Suhbat tarixini tozalash",
        parse_mode="Markdown"
    )

async def clear_history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    conversation_history[user_id] = []
    await update.message.reply_text("✅ Suhbat tarixi tozalandi!")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    user_message = update.message.text

    if user_id not in conversation_history:
        conversation_history[user_id] = []

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    conversation_history[user_id].append({
        "role": "user",
        "content": user_message
    })

    if len(conversation_history[user_id]) > 20:
        conversation_history[user_id] = conversation_history[user_id][-20:]

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT}
            ] + conversation_history[user_id],
            max_tokens=1024
        )

        assistant_message = response.choices[0].message.content

        conversation_history[user_id].append({
            "role": "assistant",
            "content": assistant_message
        })

        await update.message.reply_text(assistant_message)

    except Exception as e:
        logger.error(f"Xato: {e}")
        await update.message.reply_text(
            "⚠️ Xato yuz berdi. Iltimos, /clear bosib qaytadan urinib ko'ring."
        )

def main() -> None:
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("clear", clear_history))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    logger.info("Bot ishga tushdi...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()

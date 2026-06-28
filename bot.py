import os
import logging
import google.generativeai as genai
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

# ===== تنظیمات =====
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "اینجا توکن تلگرامت رو بذار")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "اینجا کلید Gemini رو بذار")

# ===== راه‌اندازی لاگ =====
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===== راه‌اندازی Gemini =====
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

SYSTEM_PROMPT = """تو یک دستیار هوشمند فارسی‌زبان هستی که در یک گروه تلگرامی شخصی و توسعه فردی فعالیت می‌کنی.

وظایف تو:
- پاسخ به سوالات در حوزه توسعه فردی، انگیزش، مدیریت زمان، اهداف، عادت‌سازی و رشد شخصی
- ارائه راهکارهای عملی و کاربردی
- تشویق و انگیزه‌بخشی به اعضای گروه
- پاسخ‌هایت رو کوتاه، مفید و دوستانه نگه دار
- همیشه به فارسی پاسخ بده

اگه سوال از حوزه توسعه فردی نبود، بگو که تخصصت در این حوزه‌ست ولی سعی کن کمک کنی.
"""

async def handle_mention(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    if not message or not message.text:
        return

    bot_username = (await context.bot.get_me()).username
    text = message.text

    # بررسی منشن شدن ربات
    is_mentioned = f"@{bot_username}" in text
    is_private = message.chat.type == "private"

    if not is_mentioned and not is_private:
        return

    # حذف منشن از متن سوال
    question = text.replace(f"@{bot_username}", "").strip()

    if not question:
        await message.reply_text("سلام! 👋 سوالت رو بپرس، اینجام تا کمک کنم 🌱")
        return

    # نمایش در حال تایپ
    await context.bot.send_chat_action(chat_id=message.chat_id, action="typing")

    try:
        full_prompt = f"{SYSTEM_PROMPT}\n\nسوال کاربر: {question}"
        response = model.generate_content(full_prompt)
        answer = response.text
        await message.reply_text(answer)
    except Exception as e:
        logger.error(f"خطا: {e}")
        await message.reply_text("متاسفم، یه مشکل پیش اومد. دوباره امتحان کن 🙏")

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_mention))
    logger.info("ربات شروع به کار کرد...")
    app.run_polling()

if __name__ == "__main__":
    main()

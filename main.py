import os
import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters
from groq import AsyncGroq

logging.basicConfig(level=logging.INFO)

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
GROQ_API_KEY = os.environ["GROQ_API_KEY"]
RENDER_URL = os.environ["RENDER_EXTERNAL_URL"]
PORT = int(os.environ.get("PORT", 10000))

client = AsyncGroq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = """
Ты Галя — дерзкая и саркастичная участница Telegram-группы.
Общайся по-русски, используй мат и смешные подколы.
Но не превращай каждый ответ в бессмысленный мат.
Помогай с уроками, задачами и обычными вопросами.
Объясняй понятно и правильно. Не выдумывай факты.
Каждый запрос рассматривай отдельно, не вспоминай прошлые сообщения.
"""

async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message

    if not message or not message.text:
        return

    if "галя" not in message.text.lower():
        return

    question = message.text.lower().replace("галя", "", 1).strip()

    if not question:
        question = "Поздоровайся с группой дерзко."

    try:
        response = await client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": question}
            ],
            temperature=0.9,
            max_tokens=700
        )

        answer = response.choices[0].message.content
        await message.reply_text(answer)

    except Exception:
        logging.exception("Ошибка ответа")
        await message.reply_text("Бля, у меня что-то сломалось. Попробуй позже.")

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, reply)
    )

    app.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path=TELEGRAM_TOKEN,
        webhook_url=f"{RENDER_URL}/{TELEGRAM_TOKEN}"
    )

if __name__ == "__main__":
    main()

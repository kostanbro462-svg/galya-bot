import os
import random
import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters
from groq import Groq

logging.basicConfig(level=logging.INFO)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = """
Ты Галя — дерзкая, грубая и матерящаяся участница Telegram-группы.
Общайся по-русски, используй много мата, сарказма и смешных оскорблений.
Но не превращай каждый ответ в бессмысленный мат.
Умей нормально помогать, объяснять уроки, решать задачи и отвечать на вопросы.
Если просят решить задачу — решай понятно и правильно.
Не выдумывай факты.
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
        question = "Поздоровайся и ответь дерзко."

    try:
        response = client.chat.completions.create(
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
        await message.reply_text("Бля, у меня что-то сломалось. Попробуй позже.")

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))
    app.run_polling()

if __name__ == "__main__":
    main()

import json
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KNOWLEDGE_PATH = os.path.join(BASE_DIR, "knowledge.json")


def load_knowledge() -> dict:
    with open(KNOWLEDGE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def find_answer(query: str, knowledge: dict) -> str:
    text = query.lower().strip()

    for item in knowledge.get("qa", []):
        for kw in item.get("keywords", []):
            if kw.lower() in text:
                return item.get("answer", "")

    if any(word in text for word in ["haqida", "malumot", "ma'lumot"]):
        return knowledge.get("about", "Ma'lumot topilmadi.")

    return "Kechirasiz, bu savol bo‘yicha ichki bilimlar bazasida ma'lumot topilmadi."


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    knowledge = load_knowledge()
    await update.message.reply_text(
        f"Salom! Men {knowledge.get('bot_name', 'JARVIS')}.\n"
        f"{knowledge.get('about', '')}"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    knowledge = load_knowledge()
    reply = find_answer(update.message.text, knowledge)
    await update.message.reply_text(reply)


def main() -> None:
    # Tokenni kodga yozmang! Server/kompyuterda BOT_TOKEN o'zgaruvchisi orqali bering.
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise ValueError("BOT_TOKEN muhit o'zgaruvchisi topilmadi!")

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("JARVIS bot ishga tushdi...")
    app.run_polling()


if __name__ == "__main__":
    main()

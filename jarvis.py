
import os
import subprocess
import webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# =====================================
# SOZLAMALAR
# =====================================

TOKEN = os.getenv("BOT_TOKEN", "")
OWNER_ID = int(os.getenv("OWNER_ID", "5807131666"))
MODE = os.getenv("JARVIS_MODE", "pc").lower()

if not TOKEN:
    raise RuntimeError("BOT_TOKEN sozlanmagan!")

# =====================================
# SAYTLAR
# =====================================

SITES = {
    "google": "https://google.com",
    "youtube": "https://youtube.com",
    "instagram": "https://instagram.com",
    "telegram": "https://web.telegram.org",
    "facebook": "https://facebook.com",
    "tiktok": "https://tiktok.com",
    "amazon": "https://amazon.com",
    "alibaba": "https://alibaba.com",
    "chatgpt": "https://chatgpt.com",
    "wikipedia": "https://wikipedia.org",
    "netflix": "https://netflix.com",
    "canva": "https://canva.com",
    "pinterest": "https://pinterest.com",
    "github": "https://github.com",
    "shopify": "https://shopify.com",
    "booking": "https://booking.com",
    "airbnb": "https://airbnb.com",
    "coursera": "https://coursera.org",
    "udemy": "https://udemy.com",
    "spotify": "https://open.spotify.com",
    "microsoft": "https://microsoft.com",
    "google maps": "https://maps.google.com",
    "google cloud": "https://cloud.google.com",
    "stackoverflow": "https://stackoverflow.com",
    "python": "https://python.org",
    "yandex": "https://yandex.com",
    "reddit": "https://reddit.com",
    "discord": "https://discord.com",
    "whatsapp": "https://web.whatsapp.com",
    "ebay": "https://ebay.com",
    "walmart": "https://walmart.com",
    "aliexpress": "https://aliexpress.com"
}

# =====================================
# WINDOWS ILOVALARI
# =====================================

SYSTEM_APPS = {
    "calculator": "calc.exe",
    "kalkulyator": "calc.exe",
    "notepad": "notepad.exe",
    "bloknot": "notepad.exe",
    "paint": "mspaint.exe",
    "rasm": "mspaint.exe",
    "explorer": "explorer.exe",
    "fayllar": "explorer.exe",
    "cmd": "cmd.exe",
    "powershell": "powershell.exe"
}

APP_PROCESSES = {
    "chrome": "chrome.exe",
    "notepad": "notepad.exe",
    "bloknot": "notepad.exe",
    "telegram": "Telegram.exe",
    "discord": "Discord.exe",
    "spotify": "Spotify.exe",
    "opera": "opera.exe",
    "edge": "msedge.exe",
    "firefox": "firefox.exe"
}

# =====================================
# KOMPYUTER FUNKSIYALARI
# =====================================

def get_installed_apps():
    apps = {}

    folders = [
        Path(os.environ.get("APPDATA", "")) /
        "Microsoft/Windows/Start Menu/Programs",

        Path(os.environ.get("PROGRAMDATA", "")) /
        "Microsoft/Windows/Start Menu/Programs"
    ]

    for folder in folders:
        if folder.exists():
            for shortcut in folder.rglob("*.lnk"):
                apps[shortcut.stem.lower()] = shortcut

    return apps


def open_computer_app(name):
    if os.name != "nt":
        return "Bu funksiya faqat Windows kompyuterida ishlaydi."

    name = name.lower().strip()

    if name in SYSTEM_APPS:
        subprocess.Popen([SYSTEM_APPS[name]])
        return f"{name} ochildi."

    if name in ("settings", "sozlamalar"):
        os.startfile("ms-settings:")
        return "Sozlamalar ochildi."

    apps = get_installed_apps()

    if name in apps:
        os.startfile(str(apps[name]))
        return f"{name} ochildi."

    matches = [
        (app_name, path)
        for app_name, path in apps.items()
        if name in app_name
    ]

    if len(matches) == 1:
        os.startfile(str(matches[0][1]))
        return f"{matches[0][0]} ochildi."

    if len(matches) > 1:
        return "Bir nechta ilova topildi: " + ", ".join(
            item[0] for item in matches[:10]
        )

    return "Ilova topilmadi."


def close_app(name):
    if os.name != "nt":
        return "Ilova yopish faqat Windows kompyuterida ishlaydi."

    name = name.lower().strip()

    if name not in APP_PROCESSES:
        return "Bu ilova yopish ro'yxatida yo'q."

    process = APP_PROCESSES[name]

    result = subprocess.run(
        ["taskkill", "/IM", process],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        return f"{name} yopildi."

    return f"{name} ishlamayapti yoki yopilmadi."


def computer_action(action):
    if os.name != "nt":
        return "Bu buyruq faqat Windows kompyuterida ishlaydi."

    if action == "shutdown":
        subprocess.Popen(["shutdown", "/s", "/t", "60"])
        return "Kompyuter 60 soniyadan keyin o'chadi."

    if action == "restart":
        subprocess.Popen(["shutdown", "/r", "/t", "60"])
        return "Kompyuter 60 soniyadan keyin qayta yoqiladi."

    return "Buyruq topilmadi."


def cancel_computer_action():
    if os.name != "nt":
        return "Bu buyruq Windows uchun."

    subprocess.run(["shutdown", "/a"], capture_output=True)
    return "Rejalashtirilgan amal bekor qilindi."


# =====================================
# TELEGRAM RUXSAT TEKSHIRUVI
# =====================================

def is_owner(update):
    return (
        update.effective_user is not None
        and update.effective_user.id == OWNER_ID
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        await update.message.reply_text("Sizga ruxsat berilmagan.")
        return

    await update.message.reply_text(
        "Salom! Men JARVISman.\n\n"
        "Buyruqlar:\n"
        "ilovalar\n"
        "ilova och notepad\n"
        "ilova yop notepad\n"
        "sayt och google\n"
        "kompyuter o'chir\n"
        "kompyuter qayta yoq\n"
        "bekor qil"
    )


# =====================================
# ASOSIY XABAR
# =====================================

async def main_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not is_owner(update):
        await update.message.reply_text("Sizga ruxsat berilmagan.")
        return

    original = update.message.text or ""
    message = original.lower().strip()

    if MODE == "cloud":
        await update.message.reply_text(
            "Telegram serveri ishlayapti. "
            "Kompyuter boshqaruvi uchun PC agent kerak."
        )
        return

    if os.name != "nt":
        await update.message.reply_text(
            "Kompyuter boshqaruvi faqat Windows uchun."
        )
        return

    if message == "bekor qil":
        context.user_data.pop("pending_action", None)
        await update.message.reply_text(cancel_computer_action())
        return

    if message == "ilovalar":
        apps = get_installed_apps()
        names = sorted(apps.keys())

        if not names:
            await update.message.reply_text("Ilovalar topilmadi.")
        else:
            await update.message.reply_text(
                "Kompyuterdagi ilovalar:\n" +
                "\n".join(names[:100])
            )
        return

    if message.startswith("ilova och "):
        name = message.replace("ilova och ", "", 1).strip()

        if not name:
            await update.message.reply_text("Ilova nomini yozing.")
            return

        try:
            result = open_computer_app(name)
        except Exception as error:
            result = f"Xato: {error}"

        await update.message.reply_text(result)
        return

    if message.startswith("ilova yop "):
        name = message.replace("ilova yop ", "", 1).strip()

        if name not in APP_PROCESSES:
            await update.message.reply_text(
                "Bu ilovani yopish ruxsat etilmagan."
            )
            return

        context.user_data["pending_action"] = ("close", name)

        await update.message.reply_text(
            f"{name} ilovasini yopishga rozimisiz?\n"
            "Tasdiqlash: tasdiq\n"
            "Bekor qilish: bekor qil"
        )
        return

    if message == "kompyuter o'chir":
        context.user_data["pending_action"] = ("shutdown", "")
        await update.message.reply_text(
            "Kompyuterni o'chirish uchun 'tasdiq' deb yozing."
        )
        return

    if message == "kompyuter qayta yoq":
        context.user_data["pending_action"] = ("restart", "")
        await update.message.reply_text(
            "Qayta yoqish uchun 'tasdiq' deb yozing."
        )
        return

    if message == "tasdiq":
        pending = context.user_data.pop("pending_action", None)

        if not pending:
            await update.message.reply_text(
                "Tasdiqlanadigan buyruq yo'q."
            )
            return

        action, name = pending

        if action == "close":
            result = close_app(name)
        else:
            result = computer_action(action)

        await update.message.reply_text(result)
        return

    if message.startswith("sayt och "):
        name = message.replace("sayt och ", "", 1).strip()
        url = SITES.get(name)

        if url:
            webbrowser.open(url)
            await update.message.reply_text(
                f"{name} sayti kompyuterda ochildi."
            )
        else:
            await update.message.reply_text(
                "Sayt ro'yxatda topilmadi."
            )
        return

    if message in SITES:
        webbrowser.open(SITES[message])
        await update.message.reply_text(
            f"{message} sayti ochildi."
        )
        return

    await update.message.reply_text(
        "Buyruqni tushunmadim. /start buyrug'ini yuboring."
    )


# =====================================
# RENDER HEALTH SERVER
# =====================================

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"JARVIS is running")

    def log_message(self, format, *args):
        pass


def start_health_server():
    port = int(os.getenv("PORT", "10000"))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


# =====================================
# BOTNI ISHGA TUSHIRISH
# =====================================

def main():
    if MODE == "cloud":
        Thread(
            target=start_health_server,
            daemon=True
        ).start()

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            main_message
        )
    )

    print("JARVIS ishga tushdi. Rejim:", MODE)
    app.run_polling()


if __name__ == "__main__":
    main()

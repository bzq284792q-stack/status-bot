import time
import requests
import schedule
from datetime import datetime
from telegram import Bot
from telegram.ext import Updater, CommandHandler

# === НАСТРОЙКИ ===
BOT_TOKEN = "8000253477:AAEs1TrUl_HFuY-nNx7LwdpiFa52z2U628w"
CHAT_ID = "1069618623"  # например 123456789
URLS_FILE = "urls.txt"
RUN_AT = "09:00"  # ежедневная автоматическая проверка

# === ЗАГРУЗКА САЙТОВ ===
def load_urls():
    try:
        with open(URLS_FILE, "r", encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        return []

# === ПРОВЕРКА САЙТОВ ===
def check_sites():
    urls = load_urls()
    if not urls:
        return "⚠️ Файл urls.txt пуст или не найден."

    results = []
    for url in urls:
        try:
            start = time.time()
            r = requests.get(url, timeout=10)
            duration = round(time.time() - start, 2)
            size_kb = round(len(r.content) / 1024, 1)
            code = r.status_code
            now = datetime.now().strftime("%d.%m.%Y %H:%M")

            if code == 200:
                results.append(f"✅ {url}\n{code} OK | {duration}s | {size_kb} KB | {now}")
            else:
                results.append(f"⚠️ {url}\n{code} | {duration}s | {size_kb} KB | {now}")
        except Exception as e:
            now = datetime.now().strftime("%d.%m.%Y %H:%M")
            results.append(f"🚫 {url}\nОшибка: {e} | {now}")

    return "\n\n".join(results)

# === ОТПРАВКА ОТЧЁТА ===
def send_report(context=None):
    bot = Bot(token=BOT_TOKEN)
    message = check_sites()
    bot.send_message(chat_id=CHAT_ID, text=message[:4000])

# === КОМАНДЫ ===
def handle_check(update, context):
    update.message.reply_text("⏳ Проверяю сайты...")
    report = check_sites()
    update.message.reply_text(report[:4000])

def handle_help(update, context):
    help_text = (
        "🤖 *Команды бота:*\n\n"
        "✅ /check — запустить проверку прямо сейчас\n"
        "📅 Автоматическая проверка — каждый день в 09:00\n"
        "📄 Список сайтов хранится в файле *urls.txt*\n"
        "💬 Если сайт недоступен, бот покажет ошибку.\n\n"
        "Разработчик: *Матвей Сечкин* 🚀"
    )
    update.message.reply_text(help_text, parse_mode="Markdown")

# === АВТОМАТИЧЕСКИЙ ЗАПУСК ===
def start_scheduler():
    schedule.every().day.at(RUN_AT).do(send_report)
    while True:
        schedule.run_pending()
        time.sleep(60)

# === ЗАПУСК БОТА ===
def main():
    updater = Updater(BOT_TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("check", handle_check))
    dp.add_handler(CommandHandler("help", handle_help))

    updater.start_polling()
    print("🤖 Бот запущен. Команды: /check и /help")
    send_report()  # первая проверка сразу
    start_scheduler()

if __name__ == "__main__":
    main()

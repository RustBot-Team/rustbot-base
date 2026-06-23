import logging
import asyncio
from datetime import datetime as dt
import pytz
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    ChatMemberHandler,
    CallbackContext,
)
import app
from app.config import BOT_TOKEN, WEBHOOK_URL, ADMIN_GROUP, PORT


# logger ajuda a debugar o bot, caso queira desativar, basta comentar a linha acima e descomentar a linha abaixo
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Boas vindas e obrigado por se interessar a entrar em nosso grupo! O Lasanha Furs é um grupo de furries fãs de cultura automotiva e/ou automobilismo do Brasil(18+)."
    )


async def Ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tz = pytz.timezone("America/Sao_Paulo")
    now = dt.now(tz)
    await update.message.reply_text(
        f"Bot está online, Data: {now.strftime('%d/%m/%Y %H:%M')} (Horário de Brasília). Versão atual do bot é 1.0A"
    )


async def Privacy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "� *Política de Privacidade*\n\n"
        "Este bot coleta informações mínimas para funcionar corretamente, como IDs de usuário e mensagens enviadas. As informações coletadas são utilizadas apenas para fins operacionais e não são compartilhadas com terceiros.\n\n"
        "Ao utilizar o bot, você concorda com esta política de privacidade. \n\n"
        "https://telegram.org/privacy/br#6-mensagens-de-bot \n\n"
    )


# debuga possíveis ausências de variáveis de ambiente
def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN não está definido.")

    if not WEBHOOK_URL:
        raise RuntimeError("WEBHOOK_URL não está definido.")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("Ping", Ping))
    app.add_handler(CommandHandler("Privacy", Privacy))

    webhook_path = f"/webhook/{BOT_TOKEN}"
    webhook_url = f"{WEBHOOK_URL}{webhook_path}"

    logger.info(f"Iniciando Webhook em {webhook_url}")

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    app.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path=webhook_path,
        webhook_url=webhook_url,
    )


if __name__ == "__main__":
    main()

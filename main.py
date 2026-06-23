import logging
import asyncio
from datetime import datetime as dt
import pytz
from telegram import ( 
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    CallbackQueryHandler,
)
from app.config import BOT_TOKEN, WEBHOOK_URL, ADMIN_GROUP, PORT
# As mensagens do bot foram adicionadas em um dicionário para o código ficar mais limpo. 
from app.messages import WELCOME, ABOUT, RULES, ADMINS
from app.modules.guardian import start_guardian_flow

# logger ajuda a debugar o bot, caso queira desativar, basta comentar as linhas abaixo
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        [InlineKeyboardButton("🚗 Entrar no Grupo", callback_data="join_group")],
        [InlineKeyboardButton("📖 Sobre o Grupo", callback_data="about_group")],
        [InlineKeyboardButton("📜 Regras do Grupo", callback_data="rules_group")],
        [InlineKeyboardButton("👮 Administradores", callback_data="admins_group")],
    ]

    await update.message.reply_text(
        WELCOME,
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def Ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tz = pytz.timezone("America/Sao_Paulo")
    now = dt.now(tz)
    await update.message.reply_text(
        f"Bot está online, Data: {now.strftime('%d/%m/%Y %H:%M')} (Horário de Brasília). Versão atual do bot é 1.0A"
    )

# debuga possíveis ausências de variáveis de ambiente
def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN não está definido.")

    if not WEBHOOK_URL:
        raise RuntimeError("WEBHOOK_URL não está definido.")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    await query.answer()

    match query.data:

        #case "join_group":
            #await start_guardian_flow(update, context)

        case "about_group":
            await query.message.reply_text(ABOUT)

        case "rules_group":
            await query.message.reply_text(RULES)

        case "admins_group":
            await query.message.reply_text(ADMINS)

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("Ping", Ping))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(CommandHandler("join", start_guardian_flow))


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

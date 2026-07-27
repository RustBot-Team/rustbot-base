import logging
from datetime import datetime as dt
import pytz
import asyncio
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    WebAppInfo,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    CallbackQueryHandler,
    filters,
)
from app.config import BOT_TOKEN, WEBHOOK_URL, PORT, MAIN_GROUP

# As mensagens do bot foram adicionadas em um dicionário para o código ficar mais limpo.
from app.messages import WELCOME, ABOUT, RULES, ADMINS
from app.config import ADMIN_GROUP_ID
from app.modules.guardian import adm_button, join, build_join_conversation
from app.modules.doomlist import doom

# logger ajuda a debugar o bot, caso queira desativar, basta comentar as linhas abaixo
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

MINI_APP_LINK = "https://rustbot.guaxinim.gay/"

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


async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tz = pytz.timezone("America/Sao_Paulo")
    now = dt.now(tz)
    await update.message.reply_text(
        f"Bot está online, Data: {now.strftime('%d/%m/%Y %H:%M')} (Horário de Brasília). Versão atual do bot é 2.0"
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    await query.answer()

    match query.data:
        case "join_group":
            pass

        case "about_group":
            await query.message.reply_text(ABOUT)

        case "rules_group":
            await query.message.reply_text(RULES)

        case "admins_group":
            await query.message.reply_text(ADMINS)

async def abrir_garagem_app(update: Update, context: ContextTypes.DEFAULT_TYPE):
    botao = InlineKeyboardButton(
        text="🚗 Abrir Garagem",
        url=MINI_APP_LINK, 
    )

    # Envia a mensagem e guarda a referência
    msg = await update.message.reply_text(
        "Clique no botão abaixo para abrir sua garagem.",
        reply_markup=InlineKeyboardMarkup([[botao]]),
    )

    # Apaga o comando /garagem
    try:
        await update.message.delete()
    except Exception:
        pass

    # Aguarda 20 segundos
    await asyncio.sleep(20)

    # Apaga a mensagem do botão
    try:
        await msg.delete()
    except Exception:
        pass

def main():
    # debuga possíveis ausências de variáveis de ambiente
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN não está definido.")
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start, filters=filters.ChatType.PRIVATE))
    app.add_handler(CommandHandler("ping", ping, filters=filters.ChatType.PRIVATE))
    app.add_handler(CommandHandler("garagem", abrir_garagem_app, filters=filters.Chat(MAIN_GROUP)))
    app.add_handler(build_join_conversation())
    app.add_handler(CommandHandler("doom", doom, filters=filters.Chat(ADMIN_GROUP_ID)))    
    app.add_handler(CallbackQueryHandler(button_handler, pattern=r"^(about|rules|admins)_group$"))
    app.add_handler(CallbackQueryHandler(adm_button, pattern=r"^\d+\?(Yay|Nay)$"))
    if not WEBHOOK_URL:
        logger.warning("Polling mode.")
        app.run_polling()
        return
    webhook_path = f"/webhook/{BOT_TOKEN}"
    webhook_url = f"{WEBHOOK_URL}{webhook_path}"

    logger.info(f"Iniciando Webhook em {webhook_url}")

    app.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path=webhook_path,
        webhook_url=webhook_url,
    )


if __name__ == "__main__":
    main()

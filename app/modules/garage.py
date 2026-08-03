from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes
import logging
from app.config import GROUP_ID

MINI_APP_LINK = f"https://t.me/LF_RustBot/garagem"

logger = logging.getLogger(__name__)

async def garagem_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    comando_msg_id = update.message.message_id

    botao = InlineKeyboardMarkup(
        [[InlineKeyboardButton("🚗 Abrir Garagem", callback_data=f"abrir_garagem?{comando_msg_id}")]]
    )

    await update.message.reply_text(
        "Clique pra abrir a garagem do grupo:",
        reply_markup=botao,
    )


async def abrir_garagem_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    chat_id = update.effective_chat.id
    if str(chat_id) != str(GROUP_ID):
        await query.answer("⚠️ Esse botão só funciona no grupo.")
        logger.warning(
            "GARAGEM CALLBACK | bloqueado fora do grupo | chat_id=%s", chat_id,
        )
        return

    comando_msg_id = int(query.data.split("?")[1])
    botao_msg_id = query.message.message_id

    await query.answer(url=MINI_APP_LINK)

    for msg_id in (comando_msg_id, botao_msg_id):
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=msg_id)
        except Exception:
            pass  # já apagada ou sem permissão
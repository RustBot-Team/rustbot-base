import logging
from time import time
from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Update,
    WebAppInfo,
)
from telegram.ext import ContextTypes

from app.config import GROUP_ID

logger = logging.getLogger(__name__)

MINI_APP_LINK = "https://t.me/LF_RustBot/garagem"


async def _apagar_mensagem(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    try:
        await context.bot.delete_message(chat_id=job.chat_id, message_id=job.data["message_id"])
    except Exception:
        logger.warning(
            "GARAGEM AUTO-DELETE FALHOU | chat_id=%s | msg_id=%s",
            job.chat_id, job.data["message_id"],
        )


async def garagem_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat_id = update.effective_chat.id
    comando_msg_id = update.message.message_id

    botao = InlineKeyboardMarkup(
        [[
            InlineKeyboardButton(
                "🚗 Abrir Garagem",
                web_app=WebAppInfo(url=MINI_APP_LINK),
            )
        ]]
    )

    try:
        msg = await update.message.reply_text(
            "🚗 Clica pra abrir sua garagem:",
            reply_markup=botao,
        )
        context.bot_data[user.id] = {
        "chat_id": chat_id,
        "message_id": msg.message_id,
        "created_at": time(),
}
        context.bot_data[(chat_id, user.id)] = msg.message_id
        logger.info("GARAGEM CMD | user_id=%s | chat_id=%s", user.id, chat_id)
    except Exception:
        logger.exception("GARAGEM CMD FALHOU | user_id=%s | chat_id=%s", user.id, chat_id)
        return

    try:
        await context.bot.delete_message(chat_id=chat_id, message_id=comando_msg_id)
    except Exception:
        logger.warning(
            "GARAGEM DELETE FALHOU | chat_id=%s | msg_id=%s | (provável falta de permissão de admin)",
            chat_id, comando_msg_id,
        )

import logging
from time import time

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Update,
)
from telegram.ext import (
    Application,
    ContextTypes,
)

logger = logging.getLogger(__name__)

# Link do Mini App
MINI_APP_LINK = "https://t.me/LF_RustBot/garagem"


async def garagem_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /garagem"""

    user = update.effective_user
    chat = update.effective_chat
    comando_msg = update.message

    botao = InlineKeyboardMarkup(
        [[
            InlineKeyboardButton(
                text="🚗 Abrir Garagem",
                url=MINI_APP_LINK,
            )
        ]]
    )

    try:
        msg = await comando_msg.reply_text(
            "Clique no botão abaixo para abrir a garagem do grupo",
            reply_markup=botao,
        )

        # Guarda a mensagem para ser apagada quando o Mini App abrir.
        context.bot_data[user.id] = {
            "chat_id": chat.id,
            "message_id": msg.message_id,
            "created_at": time(),
        }

        logger.info(
            "GARAGEM | user=%s chat=%s msg=%s",
            user.id,
            chat.id,
            msg.message_id,
        )

    except Exception:
        logger.exception(
            "GARAGEM CMD FALHOU | user=%s chat=%s",
            user.id,
            chat.id,
        )
        return

    # Remove o comando /garagem do grupo
    try:
        await context.bot.delete_message(
            chat_id=chat.id,
            message_id=comando_msg.message_id,
        )
    except Exception:
        logger.warning(
            "Não foi possível apagar o comando /garagem "
            "(bot provavelmente não possui permissão)."
        )


async def apagar_mensagem_garagem(
    application: Application,
    user_id: int,
) -> bool:
    """
    Chamada pelo backend do Mini App depois que o initData
    for validado.
    """

    data = application.bot_data.get(user_id)

    if not data:
        logger.warning(
            "Nenhuma mensagem pendente para user_id=%s",
            user_id,
        )
        return False

    try:
        await application.bot.delete_message(
            chat_id=data["chat_id"],
            message_id=data["message_id"],
        )

        del application.bot_data[user_id]

        logger.info(
            "Mensagem da garagem apagada | user=%s",
            user_id,
        )

        return True

    except Exception:
        logger.exception(
            "Erro apagando mensagem da garagem | user=%s",
            user_id,
        )
        return False
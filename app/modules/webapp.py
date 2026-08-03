from telegram import Update
from telegram.ext import ContextTypes


async def webapp_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if not update.message.web_app_data:
        return

    data = update.message.web_app_data.data

    if data != "garage_opened":
        return

    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    key = (chat_id, user_id)

    message_id = context.bot_data.get(key)

    if message_id:

        await context.bot.delete_message(
            chat_id=chat_id,
            message_id=message_id,
        )

        del context.bot_data[key]
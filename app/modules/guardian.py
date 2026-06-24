from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from app.config import GROUP_ID, ADMIN_GROUP_ID

async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id
    group_data = await context.bot.get_chat(GROUP_ID)
    group_name = group_data.title
    membership = await context.bot.get_chat_member(GROUP_ID, user_id)

    if membership.status not in ["left", "kicked"]:
        await context.bot.send_message(user_id, "Você já é membro do grupo!")
        return
    if membership.status == "kicked":
        await context.bot.send_message(user_id,
            "Você foi banido do grupo e não pode ser reintegrado."
        )
        return
    if membership.status == "left":
        await context.bot.send_message(user_id,
            "Sua solicitação de entrada no grupo foi enviada!"
        )
        options = [
            [
                InlineKeyboardButton(
                    "Yay", callback_data=f"2joinRequest:{user_id}?Yay"
                ),
                InlineKeyboardButton(
                    "Nay", callback_data=f"2joinRequest:{user_id}?Nay"
                ),
            ],
        ]
        reply_markup = InlineKeyboardMarkup(options)
        await context.bot.send_message(
            ADMIN_GROUP_ID,
            f"{update.effective_user.first_name} ({update.effective_user.name}) quer entrar no {group_name}.",
            reply_markup=reply_markup,
        )
        return

async def adm_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_action = query.split(':')[0]
    adm_response = query.split('?')[1]
    user_id = int(query.split(':')[1].split('?')[0])
    group_data = await context.bot.get_chat(GROUP_ID)
    group_name = group_data.title

    await query.edit_message_text(
        f"{query.message.text}\n{query.from_user.first_name} escolheu {adm_response}"
    )
    if user_action == "joinRequest":
        if adm_response == "Yay":
            link = await context.bot.create_chat_invite_link(
                GROUP_ID, member_limit=1
            )
            await context.bot.send_message(
                user_id,
                f"Você foi aprovado para entrar no grupo {group_name}! Só clicar no seguinte link: {link.invite_link}",
            )
        else:
            await context.bot.send_message(
                user_id,
                f"Seu pedido para entrar no grupo {group_name} foi negado.",
            )

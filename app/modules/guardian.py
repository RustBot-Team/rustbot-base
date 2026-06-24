import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    CommandHandler,
    ConversationHandler,
    ContextTypes,
    CallbackQueryHandler,
)
import json

USERLIST = "/data/userlist.json"


# Valida se o json existe, caso não exista cria um json vazio
def load_data():
    if not os.path.exists(USERLIST):
        os.makedirs(os.path.dirname(USERLIST), exist_ok=True)
        with open(USERLIST, "w", encoding="utf-8") as f:
            json.dump({}, f)
        return {}
    with open(USERLIST, "r", encoding="utf-8") as f:
        content = f.read().strip()
        if not content:
            return {}
        return json.loads(content)


def save_data(data):
    with open(USERLIST, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id
    group_name = context.args[0]

    group_data = load_data()

    membership = await context.bot.get_chat_member(group_data[group_name], user_id)

    if membership.status not in ["left", "kicked"]:
        await update.message.reply_text("Você já é membro do grupo!")
        return
    if membership.status == "kicked":
        await update.message.reply_text(
            "Você foi banido do grupo e não pode ser reintegrado."
        )
        return
    if membership.status == "left":
        await update.message.reply_text(
            "Sua solicitação de entrada no grupo foi enviada, aguarde alguns instantes!"
        )
        options = [
            [
                InlineKeyboardButton(
                    "Yay", callback_data=f"joinRequest:{user_id}:{group_name}?Yay"
                ),
                InlineKeyboardButton(
                    "Nay", callback_data=f"joinRequest:{user_id}:{group_name}?Nay"
                ),
            ],
        ]
        reply_markup = InlineKeyboardMarkup(options)
        await context.bot.send_message(
            group_data[group_name]["modChatId"],
            f"{update.effective_user.first_name} ({update.effective_user.name}) quer entrar no Lasanha Furs.",
            reply_markup=reply_markup,
        )
        group_data[group_name]["pendingMembers"].append(user_id)
        save_data(group_data)
        return


async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    groupData = load_data()
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        f"{query.message.text}\n{query.from_user.first_name} choose {query.data.split('?')[1]}"
    )
    query_data = query.data.split(":")
    if query_data[0] == "joinRequest":
        user = int(query_data[1])
        group_name = query_data[2].split("?")[0]
        if query.data.split("?")[1] == "Yay":
            link = await context.bot.create_chat_invite_link(
                groupData[group_name]["chatId"], member_limit=1
            )
            await context.bot.send_message(
                user,
                f"Você foi aprovado para entrar no grupo Lasanha Furs! Só clicar no seguinte link: {link.invite_link}",
            )
            groupData[group_name]["pendingMembers"].remove(user)
            save_data(groupData)
        else:
            await context.bot.send_message(
                user,
                "Seu pedido para entrar no grupo Lasanha Furs foi negado. Você pode tentar novamente mais tarde.",
            )
            groupData[group_name]["deniedUsers"].append(user)
            groupData[group_name]["pendingMembers"].remove(user)
            save_data(groupData)

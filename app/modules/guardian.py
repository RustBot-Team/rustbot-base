from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    CommandHandler,
    ContextTypes,
    CallbackQueryHandler,
    ) 
import json

DOOMLIST = "/data/doomlist.json"

# Valida se o json existe, caso não exista cria um json vazio
def load_data():
    if not os.path.exists(DOOMLIST):
        os.makedirs(os.path.dirname(DOOMLIST), exist_ok=True)
        with open(DOOMLIST, "w", encoding="utf-8") as f:
            json.dump({}, f)
        return {}
    with open(DOOMLIST, "r", encoding="utf-8") as f:
        content = f.read().strip()
        if not content:
            return {}
        return json.loads(content)  
def save_data(data):
    with open(DOOMLIST, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id
    group_name = context.args[0]

    group_data = load_data()

    membership = await context.bot.get_chat_member(
        group_data[group_name],
        user_id
    )

    if membership.status not in ["left", "kicked"]:
        await update.message.reply_text(
            "Você já é membro do grupo!"
        )
        return
    if membership.status == "kicked":
        await update.message.reply_text(
            "Você foi banido do grupo e não pode ser reintegrado."
        )
        return
    if membership.status == 'left':
        await update.message.reply_text("Sua solicitação de entrada no grupo foi enviada, aguarde alguns instantes!")
        options = [[
            InlineKeyboardButton("Yay", callback_data=f"joinRequest:{user_id}:{group_name}?Yay"),
            InlineKeyboardButton("Nay", callback_data=f"joinRequest:{user_id}:{group_name}?Nay"),
        ],]
        reply_markup = InlineKeyboardMarkup(options)
        await context.bot.send_message(group_data[group_name]["modChatId"], f"{update.effective_user.first_name} ({update.effective_user.name}) wants to join {group_name}.", reply_markup=reply_markup)
        group_data[group_name]["pendingMembers"].append(user_id)
        json.dump(group_data, open("groupData.json", "w"), indent=4)
        return
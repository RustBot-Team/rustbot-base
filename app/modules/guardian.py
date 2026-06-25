import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes,
    ChatMemberHandler,
    ConversationHandler,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
)
from app.config import GROUP_ID, ADMIN_GROUP_ID
from app.modules.questions import Q1, Q2, Q3, Q4, Q5, QUESTIONS

logger = logging.getLogger(__name__)

async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id
    username = update.effective_user.username or "sem username"
    group_data = await context.bot.get_chat(GROUP_ID)
    group_name = group_data.title
    membership = await context.bot.get_chat_member(GROUP_ID, user_id)

    logger.info(
     "JOIN REQUEST | user_id=%s | username=@%s | status=%s",
     user_id, username, membership.status
    )

    if membership.status == "kicked":
        await context.bot.send_message(
            user_id, "Você foi banido do grupo e não pode ser reintegrado."
        )
        return ConversationHandler.END

    if membership.status not in ["left", "kicked"]:
        await context.bot.send_message(user_id, "Você já é membro do grupo!")
        return ConversationHandler.END

    context.user_data.clear()

    #como a api do telegram é burra e imbecil e n consegue desambiguar left de never-joined, vai ficar assim mesmo. 
    # if membership.status == "left":
    #     await context.bot.send_message(
    #         user_id, "Sua solicitação de entrada no grupo foi enviada!"
    #     )
    #     options = [
    #         [
    #             InlineKeyboardButton("Yay", callback_data=f"{user_id}?Yay"),
    #             InlineKeyboardButton("Nay", callback_data=f"{user_id}?Nay"),
    #         ],
    #     ]
    #     reply_markup = InlineKeyboardMarkup(options)
    #     await context.bot.send_message(
    #         ADMIN_GROUP_ID,
    #         f"{update.effective_user.first_name} ({update.effective_user.name}) quer entrar no {group_name}.",
    #         reply_markup=reply_markup,
    #     )
    #     return

    await context.bot.send_message(
        user_id,
        "👋 Antes que sua solicitação alcance os administradores, "
        "por favor responda algumas perguntas!\n\n" + QUESTIONS[Q1],
        parse_mode="Markdown",
    )
    return Q1


async def handle_q1(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["q1"] = update.message.text
    await update.message.reply_text(QUESTIONS[Q2], parse_mode="Markdown")
    return Q2


async def handle_q2(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["q2"] = update.message.text
    await update.message.reply_text(QUESTIONS[Q3], parse_mode="Markdown")
    return Q3


async def handle_q3(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["q3"] = update.message.text
    await update.message.reply_text(QUESTIONS[Q4], parse_mode="Markdown")
    return Q4


async def handle_q4(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["q4"] = update.message.text
    await update.message.reply_text(QUESTIONS[Q5], parse_mode="Markdown")
    return Q5


async def handle_q5(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["q5"] = update.message.text
    user = update.effective_user
    answers = context.user_data
    username = f"@{user.username}" if user.username else "sem username"
    group_name = (await context.bot.get_chat(GROUP_ID)).title

    summary = (
        f"🔔 *Nova solicitação — {group_name}*\n\n"
        f"👤 *Usuário:* {user.first_name} ({username})\n"
        f"🆔 *ID:* `{user.id}`\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"*1. Como encontrou o grupo?*\n{answers.get('q1', '—')}\n\n"
        f"*2. Relação com o mundo automotivo?*\n{answers.get('q2', '—')}\n\n"
        f"*3. Tem carro ou moto?*\n{answers.get('q3', '—')}\n\n"
        f"*4. Aceitou as regras?*\n{answers.get('q4', '—')}\n\n"
        f"*5. Maior de 18 anos?*\n{answers.get('q5', '—')}\n"
        f"━━━━━━━━━━━━━━━━━━━━━"
    )

    await context.bot.send_message(
        ADMIN_GROUP_ID,
        summary,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("✅ Aprovar", callback_data=f"{user.id}?Yay"),
                    InlineKeyboardButton("❌ Negar", callback_data=f"{user.id}?Nay"),
                ]
            ]
        ),
    )

    await update.message.reply_text(
        "✅ Suas respostas foram enviadas para os administradores!\n"
        "Você será notificado assim que houver uma decisão. 🚗"
    )
    return ConversationHandler.END


async def cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "↩️ Solicitação cancelada. Digite /start quando quiser tentar novamente."
    )
    return ConversationHandler.END


async def adm_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = int(query.data.split("?")[0])
    adm_response = query.data.split("?")[1]

    group_data = await context.bot.get_chat(GROUP_ID)
    group_name = group_data.title

    await query.edit_message_text(
        f"{query.message.text}\n{query.from_user.first_name} escolheu {adm_response}"
    )
    if adm_response == "Yay":
        link = await context.bot.create_chat_invite_link(GROUP_ID, member_limit=1)
        join_keyboard = [
            [InlineKeyboardButton("🐾 Entrar no Grupo", url=link.invite_link)]
        ]
        join_markup = InlineKeyboardMarkup(join_keyboard)
        sent = await context.bot.send_message(
            user_id,
            f"Você foi aprovado para entrar no grupo {group_name}! Só clicar no botão a seguir: {link.invite_link}",
        )
    else:
       await context.bot.send_message(
         user_id,
        f"Seu pedido para entrar no grupo {group_name} foi negado.",
        )

def build_join_conversation() -> ConversationHandler:
    text_only = filters.TEXT & ~filters.COMMAND
    return ConversationHandler(
        entry_points=[
            CommandHandler("join", join),
            CallbackQueryHandler(join, pattern="^join_group$"),
        ],
        states={
            Q1: [MessageHandler(text_only, handle_q1)],
            Q2: [MessageHandler(text_only, handle_q2)],
            Q3: [MessageHandler(text_only, handle_q3)],
            Q4: [MessageHandler(text_only, handle_q4)],
            Q5: [MessageHandler(text_only, handle_q5)],
        },
        fallbacks=[CommandHandler("cancelar", cancelar)],
        per_user=True,
        per_chat=True,
    )

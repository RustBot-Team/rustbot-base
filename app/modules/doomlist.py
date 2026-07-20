import json
import logging
import os
from datetime import datetime as dt

from telegram import Update
from telegram.ext import ContextTypes

from app.config import ADMIN_GROUP_ID

logger = logging.getLogger(__name__)

DOOMLIST_PATH = "/data/doomlist.json"

#verifica se o json está feito, e se não estiver, cria um json vazio
def load_doomlist() -> dict:
    if not os.path.exists(DOOMLIST_PATH):
        os.makedirs(os.path.dirname(DOOMLIST_PATH), exist_ok=True)
        with open(DOOMLIST_PATH, "w", encoding="utf-8") as f:
            json.dump({}, f)
        return {}

    with open(DOOMLIST_PATH, "r", encoding="utf-8") as f:
        content = f.read().strip()

    return json.loads(content) if content else {}


def save_doomlist(data: dict) -> None:
    with open(DOOMLIST_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

#valida se o user_id está na doomlist 
def is_doomed(user_id:int)-> bool:
    doomlist = load_doomlist()
    return any(user_id in entries for entries in doomlist.values())

def doom_user(user_id: int) -> None: 
    doomlist = load_doomlist()
    today = dt.now().strftime("%Y-%m-%d %H:%M:%S")
    
    if today not in doomlist:
        doomlist[today] = []
    if user_id not in doomlist[today]:
        doomlist[today].append(user_id)

    save_doomlist(doomlist)
    logger.info("DOOM | user_id=%s adicionado na doomlist em %s", user_id, today)

async def doom(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.info("DOOM EXECUTADO")
    if update.effective_chat.id != int(ADMIN_GROUP_ID):
        return
    if not context.args:
        await update.message.reply_text("Uso: /doom <user_id>")
        return
    try:
        user_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("O user_id deve ser um número inteiro.")
        return
    
    if is_doomed(user_id):
        await update.message.reply_text(
            f"⚠️ O usuário `{user_id}` já está na doomlist.",
            parse_mode="Markdown",
        )
        return

    doom_user(user_id)
    await update.message.reply_text(
        f"💀 Usuário `{user_id}` adicionado à doomlist.",
        parse_mode="Markdown",
    )
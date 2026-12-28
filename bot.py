import os
import json
import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ChatJoinRequestHandler,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.environ["BOT_TOKEN"]
OWNER_ID = 7769513438
DATA_FILE = "data.json"

DEFAULT = {
    "text": "नमस्ते! आपकी रिक्वेस्ट मिल गई है।",
    "help_id": "",
    "voice": "",
    "video": "",
    "apk": "",
}


def load():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        for k, v in DEFAULT.items():
            d.setdefault(k, v)
        return d
    return dict(DEFAULT)


def save(d):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


async def on_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    req = update.chat_join_request
    uid = req.from_user.id
    d = load()
    try:
        if d["text"]:
            await context.bot.send_message(uid, d["text"])
        if d["voice"]:
            await context.bot.send_voice(uid, d["voice"])
        if d["video"]:
            await context.bot.send_video(uid, d["video"])
        if d["apk"]:
            await context.bot.send_document(uid, d["apk"])
        if d["help_id"]:
            await context.bot.send_message(
                uid, "किसी भी मदद के लिए मैसेज करें: " + d["help_id"]
            )
    except Exception as e:
        logging.warning("मैसेज नहीं गया: %s", e)

    # रिक्वेस्ट अपने आप अप्रूव नहीं करनी हो तो नीचे के तीन लाइन हटा दो
    try:
        await req.approve()
    except Exception as e:
        logging.warning("अप्रूव नहीं हुआ: %s", e)


def is_owner(update: Update):
    return update.effective_user and update.effective_user.id == OWNER_ID


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    await update.message.reply_text(
        "कमांड:\n"
        "/settext नया मैसेज\n"
        "/setid नई टेलीग्राम आईडी, जैसे @abc\n"
        "/show अभी क्या सेव है\n"
        "वॉइस, वीडियो या एपीके सीधे भेज दो, वे बदल जाएँगे।"
    )


async def settext(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    msg = update.message.text.partition(" ")[2].strip()
    if not msg:
        await update.message.reply_text("ऐसे लिखो: /settext आपका मैसेज")
        return
    d = load()
    d["text"] = msg
    save(d)
    await update.message.reply_text("टेक्स्ट मैसेज बदल गया।")


async def setid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    val = update.message.text.partition(" ")[2].strip()
    if not val:
        await update.message.reply_text("ऐसे लिखो: /setid @आईडी")
        return
    d = load()
    d["help_id"] = val
    save(d)
    await update.message.reply_text("टेलीग्राम आईडी बदल गई।")


async def show(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    d = load()
    await update.message.reply_text(
        "टेक्स्ट: " + (d["text"] or "खाली") + "\n"
        "आईडी: " + (d["help_id"] or "खाली") + "\n"
        "वॉइस: " + ("सेव है" if d["voice"] else "खाली") + "\n"
        "वीडियो: " + ("सेव है" if d["video"] else "खाली") + "\n"
        "एपीके: " + ("सेव है" if d["apk"] else "खाली")
    )


async def on_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    d = load()
    d["voice"] = update.message.voice.file_id
    save(d)
    await update.message.reply_text("वॉइस मैसेज सेव हो गया।")


async def on_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    d = load()
    d["video"] = update.message.video.file_id
    save(d)
    await update.message.reply_text("वीडियो सेव हो गया।")


async def on_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    doc = update.message.document
    d = load()
    d["apk"] = doc.file_id
    save(d)
    await update.message.reply_text("फाइल सेव हो गई: " + (doc.file_name or ""))


app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(ChatJoinRequestHandler(on_join_request))
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("settext", settext))
app.add_handler(CommandHandler("setid", setid))
app.add_handler(CommandHandler("show", show))
app.add_handler(MessageHandler(filters.VOICE, on_voice))
app.add_handler(MessageHandler(filters.VIDEO, on_video))
app.add_handler(MessageHandler(filters.Document.ALL, on_document))
app.run_polling(allowed_updates=Update.ALL_TYPES)

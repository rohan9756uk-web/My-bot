import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 7542845916

PUBLIC = "https://t.me/+eK2r8L5L1V1kOWU1"
PRIVATE = "https://t.me/+kGZB2LhXk9xkM2U9"

latest_video = None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📢 Public Channel Join Karo", url=PUBLIC)],
        [InlineKeyboardButton("🔒 Private Channel Join Karo", url=PRIVATE)],
        [InlineKeyboardButton("✅ Maine Join Kar Liya", callback_data="check")]
    ]
    await update.message.reply_text("Pehle dono channel join karo, fir video milegi 👇", reply_markup=InlineKeyboardMarkup(keyboard))

async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if latest_video:
        await q.message.reply_text("Ho gaya be! Join done. Ye lo video 👇")
        await q.message.reply_video(latest_video)
    else:
        await q.message.reply_text("Join ho gaya! Abhi admin ne koi video nahi dali hai. Jaise hi dalega, tujhe mil jayegi.")

async def save_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global latest_video
    if update.effective_user.id != ADMIN_ID:
        return
    if update.message.video:
        latest_video = update.message.video.file_id
        await update.message.reply_text("Ho gaya! Video save ho gayi. Ab jo bhi join karega usko yehi video dikhegi.")
    elif update.message.photo:
        latest_video = None
        await update.message.reply_text("Photo ke liye abhi video wala hi rakha hai, video bhej.")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(check, pattern="check"))
app.add_handler(MessageHandler(filters.VIDEO, save_video))
app.run_polling()

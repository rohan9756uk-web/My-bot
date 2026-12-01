import asyncio
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from telegram.error import TelegramError

TOKEN = os.environ.get("TOKEN", "YAHAN_APNA_BOT_TOKEN_DALEIN")
ADMIN_IDS = {123456789}  # Apna numeric Telegram User ID dalein
AUTO_DELETE_SECONDS = 30 * 60  # 30 minutes

# 1 Public + 1 Private channel config
CHANNELS = [
    {
        "name": "Public Channel",
        "chat_id": "@aapka_public_channel",
        "url": "https://t.me/aapka_public_channel",
    },
    {
        "name": "Private Channel",
        "chat_id": -1001234567890,  # Apne private channel ki numeric ID dalein
        "url": "https://t.me/+AbCdEfGhIjKlMnOp",  # Apni private invite link dalein
    },
]


async def get_missing_channels(bot, user_id: int) -> list[dict]:
    """Un channels ki list return karta hai jo user ne abhi tak join nahi kiye hain."""
    missing = []
    for ch in CHANNELS:
        try:
            member = await bot.get_chat_member(chat_id=ch["chat_id"], user_id=user_id)
            if member.status not in ("member", "administrator", "creator", "restricted"):
                missing.append(ch)
        except TelegramError:
            missing.append(ch)
    return missing


def join_keyboard(channels_to_join: list[dict] | None = None) -> InlineKeyboardMarkup:
    targets = channels_to_join if channels_to_join else CHANNELS
    rows = [
        [InlineKeyboardButton(f"📢 {ch['name']} Join Karein", url=ch["url"])]
        for ch in targets
    ]
    rows.append([InlineKeyboardButton("✅ Maine Dono Join Kar Liye", callback_data="check_join")])
    return InlineKeyboardMarkup(rows)


async def delete_later(bot, chat_id: int, message_id: int, delay: int):
    await asyncio.sleep(delay)
    try:
        await bot.delete_message(chat_id=chat_id, message_id=message_id)
    except TelegramError:
        pass


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    missing = await get_missing_channels(context.bot, user.id)
    if missing:
        await update.message.reply_text(
            "Bot use karne ke liye pehle dono channels join karein:",
            reply_markup=join_keyboard(missing),
        )
        return

    await update.message.reply_text(
        "Swagat hai! Aap dono channels se jude hain. Videos dekhne ke liye /videos bhejein ya koi message karein."
    )


async def check_join_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    missing = await get_missing_channels(context.bot, user_id)
    if not missing:
        await query.edit_message_text(
            "Verify ho gaya! Ab aap bot use kar sakte hain. /videos dabayein ya apna option chunein."
        )
    else:
        await query.edit_message_text(
            "Abhi sabhi required channels join nahi hue hain. Neeche diye gaye channels join karke dobara check karein:",
            reply_markup=join_keyboard(missing),
        )


async def handle_admin_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id not in ADMIN_IDS:
        return

    video = update.message.video
    if not video:
        return

    videos = context.bot_data.setdefault("videos", [])
    video_id = len(videos) + 1
    title = update.message.caption or f"Video #{video_id}"
    videos.append({"id": video_id, "file_id": video.file_id, "title": title})

    await update.message.reply_text(
        f"Video save ho gayi!\nID: {video_id}\nTitle: {title}"
    )


async def show_videos_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    missing = await get_missing_channels(context.bot, user_id)
    if missing:
        await update.message.reply_text(
            "Aapne kisi channel ko leave kar diya hai ya join nahi kiya hai. Dobara join karein:",
            reply_markup=join_keyboard(missing),
        )
        return

    videos = context.bot_data.get("videos", [])
    if not videos:
        await update.message.reply_text("Abhi bot mein koi video upload nahi hui hai.")
        return

    buttons = [
        [InlineKeyboardButton(f"🎬 {v['title']}", callback_data=f"get_vid:{v['id']}")]
        for v in videos
    ]
    await update.message.reply_text(
        "Dekhne ke liye video par click karein (30 min mein auto-delete hogi, forward off rahega):",
        reply_markup=InlineKeyboardMarkup(buttons),
    )


async def send_protected_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    missing = await get_missing_channels(context.bot, user_id)
    if missing:
        await query.message.reply_text(
            "Aap abhi dono channels mein nahi hain. Dobara join kiye bina video nahi milegi:",
            reply_markup=join_keyboard(missing),
        )
        return

    try:
        vid_num = int(query.data.split(":", 1)[1])
    except (IndexError, ValueError):
        return

    videos = context.bot_data.get("videos", [])
    selected = next((v for v in videos if v["id"] == vid_num), None)
    if not selected:
        await query.message.reply_text("Yeh video nahi mili.")
        return

    sent_msg = await context.bot.send_video(
        chat_id=query.message.chat_id,
        video=selected["file_id"],
        caption=f"{selected['title']}\n\n⏳ Yeh video 30 minute mein delete ho jayegi.",
        protect_content=True,
    )

    asyncio.create_task(
        delete_later(context.bot, sent_msg.chat_id, sent_msg.message_id, AUTO_DELETE_SECONDS)
    )


if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("videos", show_videos_menu))
    app.add_handler(CallbackQueryHandler(check_join_callback, pattern="^check_join$"))
    app.add_handler(CallbackQueryHandler(send_protected_video, pattern="^get_vid:"))
    app.add_handler(MessageHandler(filters.VIDEO, handle_admin_video))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, show_videos_menu))

    app.run_polling()

import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 7542845916
bot = telebot.TeleBot(TOKEN)

PUBLIC = "https://t.me/+eK2r8L5L1V1kOWU1"
PRIVATE = "https://t.me/+kGZB2LhXk9xkM2U9"

latest_video = None

@bot.message_handler(commands=['start'])
def start(message):
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("📢 Public Channel Join Karo", url=PUBLIC))
    markup.add(InlineKeyboardButton("🔒 Private Channel Join Karo", url=PRIVATE))
    markup.add(InlineKeyboardButton("✅ Maine Join Kar Liya", callback_data="check"))
    bot.send_message(message.chat.id, "Pehle dono channel join karo, fir video milegi 👇", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "check")
def check(call):
    if latest_video:
        bot.send_message(call.message.chat.id, "Ho gaya be! Join done. Ye lo video 👇")
        bot.send_video(call.message.chat.id, latest_video)
    else:
        bot.send_message(call.message.chat.id, "Join ho gaya! Abhi admin ne koi video nahi dali hai.")
    bot.answer_callback_query(call.id)

@bot.message_handler(content_types=['video'])
def save_video(message):
    global latest_video
    if message.from_user.id != ADMIN_ID:
        return
    latest_video = message.video.file_id
    bot.send_message(message.chat.id, "Ho gaya! Video save ho gayi. Ab jo bhi join karega usko yehi video dikhegi.")

print("Bot polling started...")
bot.infinity_polling()

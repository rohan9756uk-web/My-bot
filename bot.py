import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 7542845916
bot = telebot.TeleBot(TOKEN)

PUBLIC_LINK = "https://t.me/cricket_scoreline"
PRIVATE_LINK = "https://t.me/+GUtcQs6mNjNiYjI9"

PUBLIC_ID = -1002337302754
PRIVATE_ID = -1003032133499

latest_video = None

def is_joined(user_id, chat_id):
    try:
        m = bot.get_chat_member(chat_id, user_id)
        return m.status in ['member', 'administrator', 'creator']
    except:
        return False

@bot.message_handler(commands=['start'])
def start(message):
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("📢 Public Channel Join Karo", url=PUBLIC_LINK))
    markup.add(InlineKeyboardButton("🔒 Private Channel Join Karo", url=PRIVATE_LINK))
    markup.add(InlineKeyboardButton("✅ Maine Join Kar Liya", callback_data="check"))
    bot.send_message(message.chat.id, "Pehle dono channel join karo, fir video milegi 👇", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "check")
def check(call):
    uid = call.from_user.id
    j1 = is_joined(uid, PUBLIC_ID)
    j2 = is_joined(uid, PRIVATE_ID)
    if not j1 or not j2:
        bot.answer_callback_query(call.id, "Pehle dono channel join kar be! ❌", show_alert=True)
        bot.send_message(call.message.chat.id, "Tu ne abhi dono join nahi kiye. Pehle dono join kar fir ye button daba.")
        return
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

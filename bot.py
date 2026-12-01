import os
import telebot
from flask import Flask
from threading import Thread
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.environ.get("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot Live Hai"

@bot.message_handler(commands=['start'])
def start(m):
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("📢 Public Channel Join Karo", url="https://t.me/cricket_scoreline"))
    markup.add(InlineKeyboardButton("🔒 Private Channel Join Karo", url="https://t.me/+GUtcQs6mNjNiYjI9"))
    
    bot.send_message(m.chat.id, "Ho gaya be! Bot Live hai 🔥\n\nPehle dono channel join karo, fir score milega 👇", reply_markup=markup)

def run():
    app.run(host="0.0.0.0", port=10000)

if __name__ == "__main__":
    Thread(target=run).start()
    print("Bot polling started...")
    bot.infinity_polling()

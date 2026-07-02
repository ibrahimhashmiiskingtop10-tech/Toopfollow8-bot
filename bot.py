import os
import threading
from flask import Flask
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime, timedelta

# --- RENDER WEB SERVER CODES ---
app = Flask('')

@app.route('/')
def home():
    return "Bot is Alive!"

def run_flask():
    # Render jo port dega, ye uspar website chala dega
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)
# --------------------------------

TOKEN = '8671540784:AAE1p-mrce1CDYhuGbAJaeOSD2_jZmwuOhE'  # ⚠️ Apna Token daalein
YOUR_CHANNEL_LINK = 'https://t.me/+fG-9ushuCQdlMDE1'  # ⚠️ Apna Private Channel Link daalein

bot = telebot.TeleBot(TOKEN)
user_data = {}

def get_user(chat_id):
    if chat_id not in user_data:
        user_data[chat_id] = {'coins': 583, 'diamonds': 74, 'last_bonus': None, 'task_completed': False}
    return user_data[chat_id]

def main_menu_markup():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("🛒 Followers Store", callback_data="open_store"))
    markup.row(InlineKeyboardButton("💰 Earn Free Coins", callback_data="open_earn"))
    markup.row(InlineKeyboardButton("👤 My Profile", callback_data="open_profile"))
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    user = get_user(message.chat.id)
    text = f"👋 Welcome!\n\n💰 Coins: {user['coins']} | 💎 Diamonds: {user['diamonds']}\n\nNiche se option select karein 👇"
    bot.send_message(message.chat.id, text, reply_markup=main_menu_markup())

@bot.callback_query_handler(func=lambda call: call.data in ["open_store", "open_earn", "open_profile", "back_to_menu"])
def menu_navigation(call):
    user = get_user(call.message.chat.id)
    if call.data == "back_to_menu":
        bot.edit_message_text(f"💰 Coins: {user['coins']} | 💎 Diamonds: {user['diamonds']}\n\nSelect option:", call.message.chat.id, call.message.message_id, reply_markup=main_menu_markup())
    elif call.data == "open_profile":
        text = f"👤 **PROFILE**\n\n🆔 ID: `{call.message.chat.id}`\n🪙 Coins: {user['coins']}\n💎 Diamonds: {user['diamonds']}"
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("🔙 Back", callback_data="back_to_menu"))
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup, parse_mode="Markdown")
    elif call.data == "open_store":
        markup = InlineKeyboardMarkup()
        packages = [("👤 100 Followers | 🪙 800", "buy_100_800"), ("👤 200 Followers | 🪙 1600", "buy_200_1600")]
        for t, cb in packages: markup.add(InlineKeyboardButton(t + " ⚡ GET", callback_data=cb))
        markup.add(InlineKeyboardButton("🔙 Back", callback_data="back_to_menu"))
        bot.edit_message_text("🎯 **Store Menu:**", call.message.chat.id, call.message.message_id, reply_markup=markup, parse_mode="Markdown")
    elif call.data == "open_earn":
        markup = InlineKeyboardMarkup()
        markup.row(InlineKeyboardButton("🎁 Daily Bonus (+100 🪙)", callback_data="claim_daily"))
        markup.row(InlineKeyboardButton("📢 1. Join Our Channel", url=YOUR_CHANNEL_LINK))
        markup.row(InlineKeyboardButton("✅ 2. Verify & Claim (+200 🪙)", callback_data="verify_join"))
        markup.row(InlineKeyboardButton("🔙 Back", callback_data="back_to_menu"))
        bot.edit_message_text("💰 **Earn Coins:**", call.message.chat.id, call.message.message_id, reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data in ["claim_daily", "verify_join"])
def handle_earning(call):
    user = get_user(call.message.chat.id)
    now = datetime.now()
    if call.data == "claim_daily":
        if user['last_bonus'] is None or (now - user['last_bonus']) > timedelta(days=1):
            user['coins'] += 100
            user['last_bonus'] = now
            bot.answer_callback_query(call.id, "🎉 +100 Coins!", show_alert=True)
        else:
            bot.answer_callback_query(call.id, "⏳ 24 ghante baad aana.", show_alert=True)
    elif call.data == "verify_join":
        if not user['task_completed']:
            user['coins'] += 200
            user['task_completed'] = True
            bot.answer_callback_query(call.id, "✅ +200 Coins!", show_alert=True)
        else:
            bot.answer_callback_query(call.id, "❌ Pehle hi kar chuke ho.", show_alert=True)

@bot.callback_query_handler(func=lambda call: call.data.startswith('buy_'))
def handle_purchase(call):
    _, followers, cost = call.data.split('_')
    cost, followers = int(cost), int(followers)
    user = get_user(call.message.chat.id)
    if user['coins'] >= cost:
        user['coins'] -= cost
        bot.answer_callback_query(call.id, "✅ Order Placed!", show_alert=True)
    else:
        bot.answer_callback_query(call.id, "❌ Coins kam hain!", show_alert=True)

# --- BOT AUR SERVER START LOGIC ---
if __name__ == "__main__":
    # Website ko background thread me chalu karein
    threading.Thread(target=run_flask).start()
    
    # Telegram Bot ko main thread me chalu karein
    print("Bot is running 24/7 on Render...")
    bot.infinity_polling()

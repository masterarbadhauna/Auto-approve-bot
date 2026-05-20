#!/usr/bin/env python3
"""
🤖 Telegram Auto Accept Bot
Features:
  - Auto accept join requests
  - Force subscribe channel
  - Welcome message with channel button
  - Click to start button
  - Admin broadcast support

Requirements:
  pip install pyTelegramBotAPI requests
"""

import telebot
from telebot import types
import time
import threading

# ===================== CONFIGURATION =====================
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"          # @BotFather se token
CHANNEL_ID = "@YourChannelUsername"        # Channel username ya ID (e.g., -100xxxxxxxxx)
CHANNEL_LINK = "https://t.me/YourChannel"  # Channel invite/public link
ADMIN_IDS = [123456789]                    # Admin ka Telegram user ID
BOT_USERNAME = "YourBotUsername"           # Bot ka username (without @)
# =========================================================

bot = telebot.TeleBot(BOT_TOKEN)

# ─────────────────────────────────────────────
# ✅ HELPER: Check karo user channel member hai ya nahi
# ─────────────────────────────────────────────
def is_member(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception:
        return False

# ─────────────────────────────────────────────
# 🔗 HELPER: Force Subscribe Keyboard banana
# ─────────────────────────────────────────────
def force_sub_keyboard():
    markup = types.InlineKeyboardMarkup()
    join_btn = types.InlineKeyboardButton(
        text="📢 Join Channel",
        url=CHANNEL_LINK
    )
    check_btn = types.InlineKeyboardButton(
        text="✅ Joined! Click Here",
        callback_data="check_subscription"
    )
    markup.add(join_btn)
    markup.add(check_btn)
    return markup

# ─────────────────────────────────────────────
# 🎉 HELPER: Welcome Keyboard banana
# ─────────────────────────────────────────────
def welcome_keyboard(user_id):
    markup = types.InlineKeyboardMarkup(row_width=2)

    channel_btn = types.InlineKeyboardButton(
        text="📢 Our Channel",
        url=CHANNEL_LINK
    )
    start_btn = types.InlineKeyboardButton(
        text="🚀 Start Bot",
        url=f"https://t.me/{BOT_USERNAME}?start=welcome"
    )
    help_btn = types.InlineKeyboardButton(
        text="❓ Help",
        callback_data="help"
    )
    share_btn = types.InlineKeyboardButton(
        text="🔗 Share Bot",
        url=f"https://t.me/share/url?url=https://t.me/{BOT_USERNAME}&text=Check out this bot!"
    )

    markup.add(channel_btn, start_btn)
    markup.add(help_btn, share_btn)
    return markup

# ─────────────────────────────────────────────
# 🟢 /start COMMAND
# ─────────────────────────────────────────────
@bot.message_handler(commands=["start"])
def start_handler(message):
    user = message.from_user
    user_id = user.id
    first_name = user.first_name or "User"

    # Force Subscribe check
    if not is_member(user_id):
        text = (
            f"👋 Hello <b>{first_name}</b>!\n\n"
            f"⚠️ Bot use karne ke liye pehle humara channel join karo!\n\n"
            f"📢 Channel join karo aur phir <b>✅ Joined! Click Here</b> button dabao."
        )
        bot.send_message(
            user_id,
            text,
            parse_mode="HTML",
            reply_markup=force_sub_keyboard()
        )
        return

    # Welcome message with channel button
    param = message.text.split()
    welcome_text = (
        f"🎉 <b>Welcome, {first_name}!</b>\n\n"
        f"✅ Tum successfully bot se connected ho!\n\n"
        f"🤖 <b>Bot Features:</b>\n"
        f"  • Auto join request accept\n"
        f"  • Latest updates on channel\n"
        f"  • Fast & reliable service\n\n"
        f"📢 Hamare channel par latest updates ke liye join karo!\n\n"
        f"Koi bhi command ya help ke liye /help type karo 👇"
    )

    bot.send_message(
        user_id,
        welcome_text,
        parse_mode="HTML",
        reply_markup=welcome_keyboard(user_id)
    )

# ─────────────────────────────────────────────
# ❓ /help COMMAND
# ─────────────────────────────────────────────
@bot.message_handler(commands=["help"])
def help_handler(message):
    user_id = message.from_user.id

    if not is_member(user_id):
        bot.send_message(user_id, "⚠️ Pehle channel join karo!", reply_markup=force_sub_keyboard())
        return

    help_text = (
        "📖 <b>Help Menu</b>\n\n"
        "🔹 /start - Bot start karo\n"
        "🔹 /help - Yeh menu dekho\n"
        "🔹 /channel - Channel link pao\n\n"
        "<i>Kisi bhi samasya ke liye admin se contact karo.</i>"
    )
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("📢 Channel", url=CHANNEL_LINK))
    bot.send_message(user_id, help_text, parse_mode="HTML", reply_markup=markup)

# ─────────────────────────────────────────────
# 📢 /channel COMMAND
# ─────────────────────────────────────────────
@bot.message_handler(commands=["channel"])
def channel_handler(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("📢 Join Channel Now", url=CHANNEL_LINK))
    bot.send_message(
        message.chat.id,
        f"🔗 <b>Hamare Channel ka Link:</b>\n{CHANNEL_LINK}",
        parse_mode="HTML",
        reply_markup=markup
    )

# ─────────────────────────────────────────────
# 📣 /broadcast COMMAND (Sirf Admin ke liye)
# ─────────────────────────────────────────────
@bot.message_handler(commands=["broadcast"])
def broadcast_handler(message):
    if message.from_user.id not in ADMIN_IDS:
        bot.reply_to(message, "❌ Tumhare paas admin permission nahi hai.")
        return

    # Reply me message hona chahiye broadcast ke liye
    if not message.reply_to_message:
        bot.reply_to(message, "📌 Jo message broadcast karna hai usse reply karke /broadcast likhao.")
        return

    broadcast_msg = message.reply_to_message
    bot.reply_to(message, "📡 Broadcasting... (Yeh feature DB ke saath kaam karta hai)")

# ─────────────────────────────────────────────
# 🔔 AUTO ACCEPT JOIN REQUESTS (Channel/Group)
# ─────────────────────────────────────────────
@bot.chat_join_request_handler()
def auto_accept_join_request(join_request: types.ChatJoinRequest):
    user = join_request.from_user
    chat = join_request.chat

    try:
        # ✅ Join request approve karo
        bot.approve_chat_join_request(chat.id, user.id)
        print(f"✅ Approved: {user.first_name} ({user.id}) in {chat.title}")

        # 📩 User ko welcome DM bhejo
        try:
            welcome_text = (
                f"🎊 <b>Welcome {user.first_name}!</b>\n\n"
                f"✅ Tumhara <b>{chat.title}</b> mein join request accept ho gaya!\n\n"
                f"📢 Channel par latest updates milte rahenge.\n\n"
                f"👇 Bot ke full features ke liye neeche click karo:"
            )

            markup = types.InlineKeyboardMarkup(row_width=1)
            start_btn = types.InlineKeyboardButton(
                text="🚀 Bot Start Karo",
                url=f"https://t.me/{BOT_USERNAME}?start=joined"
            )
            channel_btn = types.InlineKeyboardButton(
                text="📢 Channel Visit Karo",
                url=CHANNEL_LINK
            )
            markup.add(start_btn, channel_btn)

            bot.send_message(
                user.id,
                welcome_text,
                parse_mode="HTML",
                reply_markup=markup
            )

        except telebot.apihelper.ApiTelegramException as e:
            # User ne bot block kiya hoga ya DM band hai
            print(f"⚠️ DM send nahi hua {user.first_name}: {e}")

    except telebot.apihelper.ApiTelegramException as e:
        print(f"❌ Join request approve nahi hua: {e}")

# ─────────────────────────────────────────────
# 🔘 CALLBACK QUERY HANDLER
# ─────────────────────────────────────────────
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    user_id = call.from_user.id
    first_name = call.from_user.first_name or "User"

    # ✅ Subscription check callback
    if call.data == "check_subscription":
        if is_member(user_id):
            bot.answer_callback_query(call.id, "✅ Verified! Welcome!", show_alert=False)
            bot.delete_message(call.message.chat.id, call.message.message_id)

            welcome_text = (
                f"🎉 <b>Welcome, {first_name}!</b>\n\n"
                f"✅ Channel join karne ka shukriya!\n\n"
                f"🤖 Ab tum bot ke saare features use kar sakte ho.\n\n"
                f"📢 Channel par latest updates milte rahenge!"
            )
            bot.send_message(
                user_id,
                welcome_text,
                parse_mode="HTML",
                reply_markup=welcome_keyboard(user_id)
            )
        else:
            bot.answer_callback_query(
                call.id,
                "❌ Abhi tak join nahi kiya! Pehle channel join karo.",
                show_alert=True
            )

    # ❓ Help callback
    elif call.data == "help":
        bot.answer_callback_query(call.id)
        help_text = (
            "📖 <b>Help Menu</b>\n\n"
            "🔹 /start - Bot start karo\n"
            "🔹 /help - Help menu\n"
            "🔹 /channel - Channel link\n\n"
            "<i>Aur features jald aa rahe hain! 🚀</i>"
        )
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🔙 Back", callback_data="back_home"))
        try:
            bot.edit_message_text(
                help_text,
                call.message.chat.id,
                call.message.message_id,
                parse_mode="HTML",
                reply_markup=markup
            )
        except Exception:
            pass

    # 🏠 Back to home
    elif call.data == "back_home":
        bot.answer_callback_query(call.id)
        welcome_text = (
            f"🎉 <b>Welcome, {first_name}!</b>\n\n"
            f"Main menu par wapas aaye! 👋\n\n"
            f"Koi bhi command use karo ya buttons click karo."
        )
        try:
            bot.edit_message_text(
                welcome_text,
                call.message.chat.id,
                call.message.message_id,
                parse_mode="HTML",
                reply_markup=welcome_keyboard(user_id)
            )
        except Exception:
            pass

# ─────────────────────────────────────────────
# 🔄 BOT POLLING START
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("🤖 Bot chal raha hai...")
    print(f"📢 Channel: {CHANNEL_ID}")
    print("✅ Auto Accept Join Requests: ON")
    print("─" * 40)

    while True:
        try:
            bot.infinity_polling(timeout=30, long_polling_timeout=30)
        except Exception as e:
            print(f"⚠️ Error: {e} — 5 second baad restart...")
            time.sleep(5)

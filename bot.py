import telebot
import requests
import time
import threading
import json
import random
import shutil

# -----------------------------
# BOT CONFIG
# -----------------------------
API_KEY = "8379524627:AAFdKZMzKXfyL3Sk4x1cec8nfZdHawaxrwo"
bot = telebot.TeleBot(API_KEY)

CONFIG_FILE = "group_config.json"
BACKUP_FILE = "group_config_backup.json"

# -----------------------------
# LOAD / SAVE CONFIG + BACKUP
# -----------------------------
def load_config():
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_config(config):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=4)
    shutil.copy(CONFIG_FILE, BACKUP_FILE)  # Backup

# -----------------------------
# FETCH COIN PRICE (DEXSCREENER ONLY)
# -----------------------------
def get_price(token_address):
    """
    Fetch USD price from Dexscreener for any token (Ethereum, Solana, BSC, etc.)
    token_address = contract address or Solana token ID
    """
    try:
        url = f"https://api.dexscreener.com/latest/dex/tokens/{token_address}"
        r = requests.get(url, timeout=10).json()
        price = r.get("pairs", [])[0].get("priceUsd")  # Get price from first pair
        if price is not None:
            return float(price)
    except Exception as e:
        print("Dexscreener API error:", e)
    return None

# -----------------------------
# HELPER: Check if user is admin
# -----------------------------
def is_admin(chat_id, user_id):
    try:
        admins = [admin.user.id for admin in bot.get_chat_administrators(chat_id)]
        return user_id in admins
    except:
        return False

# -----------------------------
# COMMANDS
# -----------------------------
@bot.message_handler(commands=['price'])
def price(message):
    chat_id = str(message.chat.id)
    config = load_config()
    group = config.get(chat_id)

    if not group or "token_address" not in group:
        bot.reply_to(message, "❗ Token not set yet. Admin must use /settoken <token_address>")
        return

    token_address = group["token_address"]
    price_val = get_price(token_address)

    if price_val is None:
        bot.reply_to(message, "❌ Could not fetch token price. Check token address.")
        return

    bot.reply_to(message, f"🐕 Token Price: ${price_val:.8f}\n🚀 WAGMI!")

@bot.message_handler(commands=['settoken'])
def set_token(message):
    chat_id = str(message.chat.id)
    user_id = message.from_user.id

    if not is_admin(chat_id, user_id):
        bot.reply_to(message, "🚫 Only admins can set tokens.")
        return

    try:
        token_address = message.text.split()[1]
    except IndexError:
        bot.reply_to(message, "❗ Usage: /settoken <token_address>")
        return

    config = load_config()
    if chat_id not in config:
        config[chat_id] = {"token_address": token_address, "alerts": []}
    else:
        config[chat_id]["token_address"] = token_address

    save_config(config)
    bot.reply_to(message, f"✅ Token set for this group.")

@bot.message_handler(commands=['setalert'])
def set_alert(message):
    chat_id = str(message.chat.id)
    user_id = message.from_user.id

    if not is_admin(chat_id, user_id):
        bot.reply_to(message, "🚫 Only admins can set alerts.")
        return

    try:
        target_price = float(message.text.split()[1])
    except:
        bot.reply_to(message, "❗ Usage: /setalert <price>")
        return

    config = load_config()
    if chat_id not in config or "token_address" not in config[chat_id]:
        bot.reply_to(message, "❗ Please set a token first with /settoken <token_address>")
        return

    if "alerts" not in config[chat_id]:
        config[chat_id]["alerts"] = []

    config[chat_id]["alerts"].append(target_price)
    save_config(config)

    bot.reply_to(message, f"🔥 Alert added! I will notify the group when token reaches ${target_price:.8f}")

@bot.message_handler(commands=['listalerts'])
def list_alerts(message):
    chat_id = str(message.chat.id)
    user_id = message.from_user.id

    if not is_admin(chat_id, user_id):
        bot.reply_to(message, "🚫 Only admins can list alerts.")
        return

    config = load_config()
    group = config.get(chat_id)
    if not group or "alerts" not in group or not group["alerts"]:
        bot.reply_to(message, "⚠ No alerts set for this group.")
        return

    alerts_list = "\n".join([f"{i+1}. {p}" for i, p in enumerate(group["alerts"])])
    bot.reply_to(message, f"📋 Current alerts:\n{alerts_list}")

@bot.message_handler(commands=['removealert'])
def remove_alert(message):
    chat_id = str(message.chat.id)
    user_id = message.from_user.id

    if not is_admin(chat_id, user_id):
        bot.reply_to(message, "🚫 Only admins can remove alerts.")
        return

    try:
        target_price = float(message.text.split()[1])
    except:
        bot.reply_to(message, "❗ Usage: /removealert <price>")
        return

    config = load_config()
    group = config.get(chat_id)

    if not group or "alerts" not in group or target_price not in group["alerts"]:
        bot.reply_to(message, f"⚠ Alert {target_price} not found.")
        return

    group["alerts"].remove(target_price)
    save_config(config)
    bot.reply_to(message, f"✅ Removed alert {target_price}.")

@bot.message_handler(commands=['clearalerts'])
def clear_alerts(message):
    chat_id = str(message.chat.id)
    user_id = message.from_user.id

    if not is_admin(chat_id, user_id):
        bot.reply_to(message, "🚫 Only admins can clear alerts.")
        return

    config = load_config()
    group = config.get(chat_id)

    if not group or "alerts" not in group or not group["alerts"]:
        bot.reply_to(message, "⚠ No alerts to clear.")
        return

    group["alerts"] = []
    save_config(config)
    bot.reply_to(message, f"⚠ All alerts cleared.")

@bot.message_handler(commands=['hype'])
def hype(message):
    hype_messages = [
        "🚀 TO THE MOOOON! WAGMI! 💎🙌",
        "🌕 Pump incoming! Hold tight! 🐶🚀",
        "🔥 Hype is real! Keep stacking! 💎",
        "🚨 Alert! Meme coin going crazy! 🚀",
        "💎💎 HODL strong! Legends only! 🚀🌕",
        "🐕 Rocket engines ON! Let's GOOOO! 🚀"
    ]
    bot.reply_to(message, random.choice(hype_messages))

# -----------------------------
# ALERT LOOP
# -----------------------------
def alert_loop():
    while True:
        try:
            config = load_config()
            for chat_id, data in config.items():
                token_address = data.get("token_address")
                alerts = data.get("alerts", [])

                if not token_address or not alerts:
                    continue

                price_val = get_price(token_address)
                if price_val is None:
                    continue

                triggered = [p for p in alerts if price_val >= p]

                for p in triggered:
                    try:
                        bot.send_message(
                            int(chat_id),
                            f"🚨 **ALERT HIT!**\nToken has reached **${price_val:.8f}** 🎉",
                            parse_mode="Markdown"
                        )
                    except:
                        pass

                # Remove triggered alerts
                if triggered:
                    config[chat_id]["alerts"] = [p for p in alerts if p not in triggered]
                    save_config(config)

        except Exception as e:
            print("Error in alert loop:", e)

        time.sleep(20)  # check every 20 seconds

# -----------------------------
# START ALERT THREAD
# -----------------------------
threading.Thread(target=alert_loop, daemon=True).start()

# -----------------------------
# BOT POLLING
# -----------------------------
print("Bot is running...")
bot.infinity_polling()
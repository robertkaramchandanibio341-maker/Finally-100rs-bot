import json
import os
import threading
from flask import Flask, jsonify
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# ======== BAS YAHI CHANGE KAR ========
BOT_TOKEN = "8639960336:AAG1gmd4DPETqiiYmTdnt_9WudmLmc-8oRY"  # @BotFather se naya token le lena
OWNER_ID = 8986441675
# ====================================

# Flask app for port binding
flask_app = Flask(__name__)

@flask_app.route('/')
def home():
    return jsonify({"status": "alive", "bot": "running"}), 200

@flask_app.route('/health')
def health():
    return jsonify({"status": "ok"}), 200

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    flask_app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)

# Bot data storage
DATA_FILE = "data.json"

if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        data = json.load(f)
        LINKS = data.get("links", [])
        ADMINS = data.get("admins", [OWNER_ID])
else:
    LINKS = []
    ADMINS = [OWNER_ID]

def save():
    with open(DATA_FILE, "w") as f:
        json.dump({"links": LINKS, "admins": ADMINS}, f)

def fancy_text(text):
    result = []
    for char in text:
        if 'A' <= char <= 'Z':
            result.append(chr(ord(char) + 127361))
        elif 'a' <= char <= 'z':
            result.append(chr(ord(char) + 127363))
        else:
            result.append(char)
    return ''.join(result)

async def start(update, context):
    user_name = update.effective_user.first_name
    fancy_name = fancy_text(user_name)
    text = f"𝘞𝘦𝘭𝘤𝘰𝘮𝘦 {fancy_name}!"
    
    buttons = []
    for link in LINKS:
        buttons.append([InlineKeyboardButton("𝘑𝘰𝘪𝘯", url=link)])
    
    reply_markup = InlineKeyboardMarkup(buttons) if buttons else None
    await update.message.reply_text(text, reply_markup=reply_markup)

async def add_link(update, context):
    user = update.effective_user.id
    if user not in ADMINS:
        await update.message.reply_text("𝘕𝘰 𝘱𝘦𝘳𝘮𝘪𝘴𝘴𝘪𝘰𝘯")
        return
    try:
        link = context.args[0]
        if link.startswith(("http://", "https://")):
            LINKS.append(link)
            save()
            await update.message.reply_text(f"𝘓𝘪𝘯𝘬 𝘢𝘥𝘥𝘦𝘥! 𝘛𝘰𝘵𝘢𝘭: {len(LINKS)}")
        else:
            await update.message.reply_text("𝘐𝘯𝘷𝘢𝘭𝘪𝘥 𝘭𝘪𝘯𝘬")
    except:
        await update.message.reply_text("𝘜𝘴𝘦: /add https://t.me/joinchat/abc")

async def remove_link(update, context):
    user = update.effective_user.id
    if user not in ADMINS:
        await update.message.reply_text("𝘕𝘰 𝘱𝘦𝘳𝘮𝘪𝘴𝘴𝘪𝘰𝘯")
        return
    if not LINKS:
        await update.message.reply_text("𝘕𝘰 𝘭𝘪𝘯𝘬𝘴 𝘵𝘰 𝘳𝘦𝘮𝘰𝘷𝘦")
        return
    keyboard = []
    for i, link in enumerate(LINKS):
        short = link[:30] + "..." if len(link) > 30 else link
        keyboard.append([InlineKeyboardButton(f"𝘙𝘦𝘮𝘰𝘷𝘦 {i+1}", callback_data=f"rem_{i}")])
    await update.message.reply_text("𝘚𝘦𝘭𝘦𝘤𝘵 𝘭𝘪𝘯𝘬 𝘵𝘰 𝘳𝘦𝘮𝘰𝘷𝘦:", reply_markup=InlineKeyboardMarkup(keyboard))

async def view_links(update, context):
    if not LINKS:
        await update.message.reply_text("𝘕𝘰 𝘭𝘪𝘯𝘬𝘴 𝘢𝘥𝘥𝘦𝘥 𝘺𝘦𝘵")
        return
    msg = "𝘠𝘰𝘶𝘳 𝘓𝘪𝘯𝘬𝘴:\n\n"
    for i, link in enumerate(LINKS):
        msg += f"{i+1}. {link}\n"
    await update.message.reply_text(msg)

async def add_admin(update, context):
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("𝘖𝘯𝘭𝘺 𝘰𝘸𝘯𝘦𝘳 𝘤𝘢𝘯 𝘢𝘥𝘥 𝘢𝘥𝘮𝘪𝘯")
        return
    try:
        new = int(context.args[0])
        if new not in ADMINS:
            ADMINS.append(new)
            save()
            await update.message.reply_text(f"𝘈𝘥𝘮𝘪𝘯 𝘢𝘥𝘥𝘦𝘥: {new}")
        else:
            await update.message.reply_text("𝘈𝘭𝘳𝘦𝘢𝘥𝘺 𝘢𝘯 𝘢𝘥𝘮𝘪𝘯")
    except:
        await update.message.reply_text("𝘜𝘴𝘦: /addadmin 123456789")

async def remove_admin(update, context):
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("𝘖𝘯𝘭𝘺 𝘰𝘸𝘯𝘦𝘳 𝘤𝘢𝘯 𝘳𝘦𝘮𝘰𝘷𝘦 𝘢𝘥𝘮𝘪𝘯")
        return
    try:
        old = int(context.args[0])
        if old in ADMINS and old != OWNER_ID:
            ADMINS.remove(old)
            save()
            await update.message.reply_text(f"𝘈𝘥𝘮𝘪𝘯 𝘳𝘦𝘮𝘰𝘷𝘦𝘥: {old}")
        else:
            await update.message.reply_text("𝘕𝘰𝘵 𝘧𝘰𝘶𝘯𝘥 𝘰𝘳 𝘤𝘢𝘯𝘯𝘰𝘵 𝘳𝘦𝘮𝘰𝘷𝘦 𝘰𝘸𝘯𝘦𝘳")
    except:
        await update.message.reply_text("𝘜𝘴𝘦: /removeadmin 123456789")

async def admin_panel(update, context):
    if update.effective_user.id not in ADMINS:
        await update.message.reply_text("𝘕𝘰 𝘢𝘤𝘤𝘦𝘴𝘴")
        return
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("𝘈𝘥𝘥 𝘓𝘪𝘯𝘬", callback_data="add")],
        [InlineKeyboardButton("𝘙𝘦𝘮𝘰𝘷𝘦 𝘓𝘪𝘯𝘬", callback_data="rem")],
        [InlineKeyboardButton("𝘝𝘪𝘦𝘸 𝘓𝘪𝘯𝘬𝘴", callback_data="view")]
    ])
    await update.message.reply_text("𝘈𝘥𝘮𝘪𝘯 𝘗𝘢𝘯𝘦𝘭", reply_markup=kb)

async def callback(update, context):
    q = update.callback_query
    await q.answer()
    data = q.data
    
    if data == "add":
        await q.edit_message_text("𝘚𝘦𝘯𝘥 𝘭𝘪𝘯𝘬 𝘶𝘴𝘪𝘯𝘨: /add https://t.me/yourlink")
    elif data == "rem":
        if not LINKS:
            await q.edit_message_text("𝘕𝘰 𝘭𝘪𝘯𝘬𝘴 𝘵𝘰 𝘳𝘦𝘮𝘰𝘷𝘦")
        else:
            keyboard = []
            for i, link in enumerate(LINKS):
                short = link[:30] + "..." if len(link) > 30 else link
                keyboard.append([InlineKeyboardButton(f"𝘙𝘦𝘮𝘰𝘷𝘦 {i+1}", callback_data=f"rem_{i}")])
            await q.edit_message_text("𝘚𝘦𝘭𝘦𝘤𝘵:", reply_markup=InlineKeyboardMarkup(keyboard))
    elif data == "view":
        if not LINKS:
            await q.edit_message_text("𝘕𝘰 𝘭𝘪𝘯𝘬𝘴")
        else:
            msg = "𝘓𝘪𝘯𝘬𝘴:\n" + "\n".join([f"{i+1}. {link}" for i, link in enumerate(LINKS)])
            await q.edit_message_text(msg)
    elif data.startswith("rem_"):
        idx = int(data.split("_")[1])
        if 0 <= idx < len(LINKS):
            LINKS.pop(idx)
            save()
            await q.edit_message_text("𝘓𝘪𝘯𝘬 𝘳𝘦𝘮𝘰𝘷𝘦𝘥")
        else:
            await q.edit_message_text("𝘐𝘯𝘷𝘢𝘭𝘪𝘥")

def main():
    # Start Flask server for port binding
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    
    # Start Telegram bot
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add_link))
    app.add_handler(CommandHandler("remove", remove_link))
    app.add_handler(CommandHandler("view", view_links))
    app.add_handler(CommandHandler("addadmin", add_admin))
    app.add_handler(CommandHandler("removeadmin", remove_admin))
    app.add_handler(CommandHandler("admin", admin_panel))
    app.add_handler(CallbackQueryHandler(callback))
    
    print("✅ Bot is running with port binding...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()

import os
import time
import threading
import requests

from flask import Flask
from pymongo import MongoClient

from pyrogram import Client, filters, idle
from pyrogram.types import Message

# --- MongoDB Config ---
MONGO_URL = "mongodb+srv://dxsimu:mnbvcxzdx@dxsimu.0qrxmsr.mongodb.net/?appName=dxsimu"
mongo_client = MongoClient(MONGO_URL)
db = mongo_client["BUY-X"]
session_col = db["session"]

# Check if session exists in DB
db_session = session_col.find_one({"_id": "bot_session"})
session_string = db_session["string"] if db_session else None

# --- Configs & Credentials ---

API_ID = 37810310
API_HASH = "9372c3054e5a77e7ba5f45341e7785b9"
ADMINS = ["@DARKLHACKING001", "@Darkobito_0"] # Ekhane ID o use korte paren

# Initialize Client: DB theke string pele ota diye login korbe, na hole in-memory session toiri korbe
if session_string:
    app = Client("my_account_system", api_id=API_ID, api_hash=API_HASH, session_string=session_string)
else:
    app = Client("my_account_system", api_id=API_ID, api_hash=API_HASH, in_memory=True)

# --- State Management ---

# User der current step track korar jonno dictionary
user_states = {}

# --- Fancy Font Dictionary ---

SMALL_CAPS = str.maketrans(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "ᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢ"
)

def fancy(text: str) -> str:
    return text.translate(SMALL_CAPS)

# --- Render Keep-Alive Web Server ---

web_app = Flask(__name__)

@web_app.route('/')
def home():
    return "Userbot is Alive and Running!"

def run_server():
    port = int(os.environ.get('PORT', 8080))
    web_app.run(host="0.0.0.0", port=port)

def keep_alive_ping():
    port = int(os.environ.get('PORT', 8080))
    URL = os.environ.get('RENDER_EXTERNAL_URL', f"http://localhost:{port}")
    while True:
        try:
            requests.get(URL)
            print(f"[+] Pinging server ({URL}) to stay awake...")
        except Exception as e:
            print(f"[-] Ping failed: {e}")
        time.sleep(300) # Ping every 5 minutes

# --- Handlers ---

# 1. Catch Trigger Message
@app.on_message(filters.private & ~filters.me)
async def catch_trigger(client: Client, message: Message):
    text = message.text or ""
    trigger_text_fancy = "ɪ ᴡᴀɴᴛ ᴛᴏ ʙᴜʏ ᴄᴏɪɴ"
    trigger_text_normal = "i want to buy coin"
    
    # Check if trigger text is in message (case insensitive)
    if trigger_text_fancy in text or trigger_text_normal in text.lower():
        user_id = message.from_user.id
        user_states[user_id] = {"step": "selecting_lang"}
        
        reply_msg = (
            "<b>┏━「 sᴇʟᴇᴄᴛ ʟᴀɴɢ 」━┓</b>\n"
            "<b>┣ 1. ᴇɴɢʟɪsʜ</b>\n"
            "<b>┣ 2. ʙᴀɴɢʟᴀ</b>\n"
            "<b>┣ 3. ʜɪɴᴅɪ</b>\n"
            "<b>┗━━━━━━━━━━┛</b>\n\n"
            "<i>(ʀᴇᴘʟʏ ᴡɪᴛʜ 1, 2, ᴏʀ 3 ᴛᴏ sᴇʟᴇᴄᴛ ʏᴏᴜʀ ʟᴀɴɢᴜᴀɢᴇ)</i>"
        )
        await message.reply_text(reply_msg)
        return

    # Handle Language Selection
    if user_id in user_states and user_states[user_id].get("step") == "selecting_lang":
        choice = text.strip()
        lang_map = {"1": "ᴇɴɢʟɪsʜ", "2": "ʙᴀɴɢʟᴀ", "3": "ʜɪɴᴅɪ"}
        
        if choice in lang_map:
            selected_lang = lang_map[choice]
            user_states[user_id]["lang"] = selected_lang
            user_states[user_id]["step"] = "selecting_plan"
            
            # Dashboard build
            mention = message.from_user.mention
            dashboard = (
                "<b>┏━━「 ᴅᴀsʜʙᴏᴀʀᴅ 」━━┓\n"
                "┃ ┏─「 ᴜsᴇʀ ᴘʀᴏғɪʟᴇ 」\n"
                f"┃ ┃ 👤 ɴᴀᴍᴇ: {mention}\n"
                f"┃ ┃ 🆔 ɪᴅ: {user_id}\n"
                f"┃ ┃ 🔤 ʟᴀɴɢ:: {selected_lang}\n"
                "┃ ┗───────────╼\n"
                "┃ ┏─「 ʙᴜʏ ᴄᴏɪɴ 」\n"
                "┃ ┃  1. ₹30 = 60 ᴄᴏɪɴ\n"
                "┃ ┃  2. ₹50 = 105 ᴄᴏɪɴ\n"
                "┃ ┃  3. ₹100 = 210 ᴄᴏɪɴ\n"
                "┃ ┃  4. ₹200 = 330 ᴄᴏɪɴ\n"
                "┃ ┃  5. ₹300 = 2 ᴍᴏɴᴛʜ ғʀᴇᴇ\n"
                "┃ ┃  6. ₹500 = 5 ᴍᴏɴᴛʜ ғʀᴇᴇ\n"
                "┃ ┃  7. ₹1000 = 1 ʏᴇᴀʀ ғʀᴇᴇ\n"
                "┃ ┗───────────╼\n"
                "┗━━━━━━━━━━━━━┛</b>\n\n"
                "<i>(ʀᴇᴘʟʏ ᴡɪᴛʜ ᴛʜᴇ ɴᴜᴍʙᴇʀ ᴏғ ʏᴏᴜʀ ᴅᴇsɪʀᴇᴅ ᴘʟᴀɴ, ᴇ.ɢ., '1' ғᴏʀ ₹30)</i>"
            )
            await message.reply_text(dashboard)
        else:
            await message.reply_text(fancy("ɪɴᴠᴀʟɪᴅ ᴄʜᴏɪᴄᴇ! ᴘʟᴇᴀsᴇ ʀᴇᴘʟʏ ᴡɪᴛʜ 1, 2, ᴏʀ 3"))
        return

    # Handle Plan Selection
    if user_id in user_states and user_states[user_id].get("step") == "selecting_plan":
        plans_map = {
            "1": "₹30 = 60 ᴄᴏɪɴ", "2": "₹50 = 105 ᴄᴏɪɴ", "3": "₹100 = 210 ᴄᴏɪɴ",
            "4": "₹200 = 330 ᴄᴏɪɴ", "5": "₹300 = 2 ᴍᴏɴᴛʜ ғʀᴇᴇ", 
            "6": "₹500 = 5 ᴍᴏɴᴛʜ ғʀᴇᴇ", "7": "₹1000 = 1 ʏᴇᴀʀ ғʀᴇᴇ"
        }
        choice = text.strip()
        
        if choice in plans_map:
            selected_plan = plans_map[choice]
            selected_lang = user_states[user_id]["lang"]
            mention = message.from_user.mention
            
            # Send alert to Admins
            admin_msg = (
                "<b>┏━「 ɴᴇᴡ ᴏʀᴅᴇʀ ᴀʟᴇʀᴛ: 」</b>\n"
                f"<b>┣ sᴇʟᴇᴄᴛᴇᴅ:</b> {selected_plan}\n"
                f"<b>┣ ᴜsᴇʀ:</b> {mention} (<code>{user_id}</code>)\n"
                "<b>┗━╼</b>"
            )
            for admin in ADMINS:
                try:
                    await client.send_message(admin, admin_msg)
                except Exception as e:
                    print(f"Failed to send to {admin}: {e}")
            
            # Owner Offline Message based on Language selection (Fancy Font)
            offline_msg = ""
            if selected_lang == "ʙᴀɴɢʟᴀ":
                offline_msg = fancy("Amar owner ekhon online ney, asle apnar message er reply korbe.")
            elif selected_lang == "ʜɪɴᴅɪ":
                offline_msg = fancy("Mera owner abhi online nahi hai, online aane par aapko reply karega.")
            else:
                offline_msg = fancy("My owner is currently offline, he will reply to your message when he comes online.")
                
            await message.reply_text(f"<b>{offline_msg}</b>")
            
            # Clear user state after completion
            del user_states[user_id]
        else:
            await message.reply_text(fancy("Invalid plan! Please reply with a number between 1 and 7."))
        return


# Async Function to save session if it's running for the first time
async def start_bot():
    if not session_string:
        print("[!] Generating new String Session...")
        new_session = await app.export_session_string()
        session_col.update_one(
            {"_id": "bot_session"}, 
            {"$set": {"string": new_session}}, 
            upsert=True
        )
        print("[+] Success! New Session String saved to Database.")
    print("[+] Userbot is running properly...")
    await idle()


if __name__ == "__main__":
    # Start web server in a background thread
    threading.Thread(target=run_server, daemon=True).start()
    
    # Start pinging loop in a background thread
    threading.Thread(target=keep_alive_ping, daemon=True).start()
    
    print("[+] Userbot is starting...")
    app.run(start_bot())

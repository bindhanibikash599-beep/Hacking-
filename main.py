import os
import telebot
import requests
import psycopg2
import socket
import phonenumbers
import random
from phonenumbers import geocoder, carrier
from flask import Flask, request
from threading import Thread
from telebot import types
from PIL import Image
from PIL.ExifTags import TAGS

# --- 1. CONFIGURATION ---
BOT_TOKEN = os.environ.get('bot_token')
SHODAN_API_KEY = os.environ.get('SHODAN_API_KEY') # Vy77MvcoTrfYOHrFr1Wo9FP8WI2rBhQf
DATABASE_URL = os.environ.get('DATABASE_URL')
CHANNEL_ID = os.environ.get('CHANNEL_ID') 
ADMIN_ID = int(os.environ.get('ADMIN_ID', 0))

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# --- HACKER UI ELEMENTS ---
DIVIDER = "☣️ ──────── ⚡️ ──────── ☣️"
FOOTER = f"\n{DIVIDER}\n👨‍💻 **Bot Made By Bikash Bindhani** 👑"

# --- 2. DATABASE (Stability & Registration) ---
def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

def init_db():
    try:
        conn = get_db_connection(); cur = conn.cursor()
        cur.execute('''CREATE TABLE IF NOT EXISTS users 
                       (user_id BIGINT PRIMARY KEY, joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        conn.commit(); cur.close(); conn.close()
    except Exception as e: print(f"DB Init Error: {e}")

# --- 3. FORCE JOIN CHECK ---
def is_subscribed(user_id):
    if not CHANNEL_ID: return True
    try:
        status = bot.get_chat_member(CHANNEL_ID, user_id).status
        return status in ['member', 'administrator', 'creator']
    except: return True

# --- 4. FLASK SERVER (Render Keep-Alive) ---
@app.route('/')
def home(): return "🔥 Hacker God-Mode v13.0 by Bikash Bindhani is Active!"

def run_flask():
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 8080)))

# --- 5. BOT TOOLS LOGIC ---

@bot.message_handler(commands=['start'])
def start(message):
    uid = message.from_user.id
    if not is_subscribed(uid):
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("📢 JOIN HACKER CHANNEL", url=f"https://t.me/{CHANNEL_ID.replace('@','')}"))
        markup.add(types.InlineKeyboardButton("🔄 REFRESH ACCESS", callback_data="check_join"))
        bot.send_message(message.chat.id, 
            f"⚠️ **ACCESS DENIED!**\n{DIVIDER}\n"
            "🛡️ You must join our channel to use these **God-Mode Hacker Tools**." + FOOTER, 
            reply_markup=markup, parse_mode="Markdown")
        return

    # Register user in DB
    try:
        conn = get_db_connection(); cur = conn.cursor()
        cur.execute("INSERT INTO users (user_id) VALUES (%s) ON CONFLICT (user_id) DO NOTHING", (uid,))
        conn.commit(); cur.close(); conn.close()
    except: pass

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add("🛰️ SHODAN RECON", "🔍 SUBDOMAIN FINDER")
    markup.add("📧 TEMP MAIL", "📱 PHONE OSINT")
    markup.add("🕵️‍♂️ ADMIN FINDER", "🌐 DNS RECON")
    markup.add("🔗 REVERSE IP", "🛡️ PROXY/VPN CHECK")
    markup.add("🛠️ TECH STACK", "🎭 FAKE IDENTITY")
    markup.add("🖼️ METADATA Forensics", "👤 USERNAME TRACKER")
    markup.add("🔐 HASH IDENTIFIER", "📄 SOURCE CODE")
    if uid == ADMIN_ID: markup.add("📢 BROADCAST")

    bot.send_message(message.chat.id, 
        f"💀 **GOD-MODE HACKER SUITE v13.0** 💀\n{DIVIDER}\n"
        "👋 Welcome Agent! Terminal Decrypted.\n\n"
        "⚡ **Select your weapon:**" + FOOTER, 
        reply_markup=markup, parse_mode="Markdown")

# --- TOOLS HANDLERS ---

@bot.message_handler(func=lambda m: m.text == "🛰️ SHODAN RECON")
def shodan_tool(message):
    msg = bot.send_message(message.chat.id, "🎯 **Enter Target IP:**\n(Example: 8.8.8.8)")
    bot.register_next_step_handler(msg, process_shodan)

def process_shodan(message):
    try:
        ip = message.text
        bot.send_chat_action(message.chat.id, 'typing')
        res = requests.get(f"https://api.shodan.io/shodan/host/{ip}?key={SHODAN_API_KEY}").json()
        ports = ", ".join([str(p) for p in res.get('ports', [])])
        info = (
            f"🛰️ **SHODAN RECON REPORT**\n{DIVIDER}\n"
            f"📍 **IP:** `{ip}`\n"
            f"🏢 **ORG:** `{res.get('org', 'N/A')}`\n"
            f"🔌 **OPEN PORTS:** `{ports}`\n"
            f"⚠️ **VULNS:** `{', '.join(res.get('vulns', []))[:100] or 'None'}`" + FOOTER
        )
        bot.send_message(message.chat.id, info, parse_mode="Markdown")
    except: bot.reply_to(message, "❌ **Error:** Shodan API fail." + FOOTER)

@bot.message_handler(func=lambda m: m.text == "📧 TEMP MAIL")
def temp_mail_tool(message):
    try:
        res = requests.get("https://www.1secmail.com/api/v1/?action=genRandomMailbox&count=1").json()
        mail = res[0]; u, d = mail.split('@')
        bot.send_message(message.chat.id, 
            f"📧 **ANONYMOUS EMAIL GENERATED**\n{DIVIDER}\n"
            f"📬 **Email:** `{mail}`\n\n"
            f"📥 Check inbox:\n`/check {u} {d}`" + FOOTER, parse_mode="Markdown")
    except: bot.reply_to(message, "❌ **Error:** Mail API down." + FOOTER)

@bot.message_handler(commands=['check'])
def check_mail_cmd(message):
    try:
        u, d = message.text.split()[1], message.text.split()[2]
        res = requests.get(f"https://www.1secmail.com/api/v1/?action=getMessages&login={u}&domain={d}").json()
        if not res: bot.reply_to(message, "📭 **Inbox Empty!**"); return
        mid = res[0]['id']
        email = requests.get(f"https://www.1secmail.com/api/v1/?action=readMessage&login={u}&domain={d}&id={mid}").json()
        bot.send_message(message.chat.id, f"📩 **MESSAGE DECRYPTED**\n{DIVIDER}\n👤 **From:** {email['from']}\n📄 **Body:**\n`{email['textBody'][:800]}`" + FOOTER, parse_mode="Markdown")
    except: bot.reply_to(message, "⚠️ Usage: `/check [user] [domain]`" + FOOTER)

@bot.message_handler(func=lambda m: m.text == "🖼️ METADATA Forensics")
def meta_instruction(message):
    bot.send_message(message.chat.id, "🖼️ **Send any photo directly to extract hidden metadata (EXIF).**" + FOOTER)

@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    bot.send_chat_action(message.chat.id, 'upload_document')
    try:
        file_info = bot.get_file(message.photo[-1].file_id)
        down = bot.download_file(file_info.file_path)
        with open("bk.jpg", 'wb') as f: f.write(down)
        img = Image.open("bk.jpg"); exif = img._getexif()
        res = f"📸 **IMAGE FORENSICS RESULT**\n{DIVIDER}\n"
        if exif:
            for tag, val in exif.items(): res += f"🔹 {TAGS.get(tag, tag)}: `{val}`\n"
        else: res += "❌ No hidden metadata found."
        bot.send_message(message.chat.id, res[:4000] + FOOTER, parse_mode="Markdown")
        os.remove("bk.jpg")
    except: bot.reply_to(message, "❌ Processing failed." + FOOTER)

@bot.message_handler(func=lambda m: m.text == "📱 PHONE OSINT")
def phone_start(message):
    msg = bot.send_message(message.chat.id, "📱 **Enter Number (+91XXXXXX):**")
    bot.register_next_step_handler(msg, process_phone)

def process_phone(message):
    try:
        num = phonenumbers.parse(message.text)
        loc = geocoder.description_for_number(num, "en")
        isp = carrier.name_for_number(num, "en")
        bot.reply_to(message, f"📱 **PHONE REPORT**\n{DIVIDER}\n📍 Location: `{loc}`\n🏢 Carrier: `{isp}`" + FOOTER, parse_mode="Markdown")
    except: bot.reply_to(message, "❌ Invalid number." + FOOTER)

@bot.message_handler(func=lambda m: m.text == "🕵️‍♂️ ADMIN FINDER")
def admin_start(message):
    msg = bot.send_message(message.chat.id, "🕵️‍♂️ **Enter Target URL (google.com):**")
    bot.register_next_step_handler(msg, process_admin)

def process_admin(message):
    try:
        url = message.text.rstrip('/')
        if not url.startswith("http"): url = "http://" + url
        paths = ['/admin', '/login', '/wp-login.php', '/panel', '/dashboard']
        found = [url + p for p in paths if requests.get(url + p, timeout=2).status_code == 200]
        bot.send_message(message.chat.id, f"✅ **Admin Panels Found:**\n\n" + "\n".join(found) if found else "❌ No panels found." + FOOTER)
    except: bot.reply_to(message, "❌ Scan failed." + FOOTER)

# Admin Broadcast by Bikash Bindhani
@bot.message_handler(func=lambda m: m.text == "📢 BROADCAST")
def broadcast_cmd(message):
    if message.from_user.id == ADMIN_ID:
        msg = bot.send_message(message.chat.id, "📢 **Enter message for all users:**")
        bot.register_next_step_handler(msg, send_all)

def send_all(message):
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute("SELECT user_id FROM users"); users = cur.fetchall()
    cur.close(); conn.close()
    for u in users:
        try: bot.send_message(u[0], f"📢 **SYSTEM BROADCAST**\n{DIVIDER}\n\n{message.text}" + FOOTER, parse_mode="Markdown")
        except: continue
    bot.send_message(ADMIN_ID, "✅ **Sent!**" + FOOTER)

@bot.callback_query_handler(func=lambda call: call.data == "check_join")
def refresh_access(call):
    if is_subscribed(call.from_user.id):
        bot.delete_message(call.message.chat.id, call.message.message_id)
        start(call.message)
    else: bot.answer_callback_query(call.id, "❌ Join the channel first!", show_alert=True)

if __name__ == "__main__":
    init_db()
    Thread(target=lambda: app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 8080)))).start()
    print("Bot Made By Bikash Bindhani is Online!")
    bot.infinity_polling()

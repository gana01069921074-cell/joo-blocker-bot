import telebot
from telebot import types
import os

# --- إعدادات المطور الأساسي (يوسف) ---
OWNER_ID = 7399326697
API_TOKEN = '8317004880:AAFLVZ23kEdhulrk_sKf732N74gRHeGNilE'

bot = telebot.TeleBot(API_TOKEN)
DB_FILE = "scammers_list.txt"
ADMINS_FILE = "admins_list.txt" # ملف لتخزين أيدي المشرفين

# التأكد من وجود الملفات
for file in [DB_FILE, ADMINS_FILE]:
    if not os.path.exists(file):
        open(file, "w").close()

def get_data(filename):
    with open(filename, "r") as f:
        return [line.strip() for line in f.readlines() if line.strip()]

@bot.message_handler(commands=['start'])
def start(message):
    user_id = str(message.from_user.id)
    admins = get_data(ADMINS_FILE)
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🔍 البحث عن نصاب", callback_data="search_menu"),
        types.InlineKeyboardButton("⚠️ إبلاغ عن نصاب (دليل)", url="https://t.me/HX_H2"),
        types.InlineKeyboardButton("🚫 عرض قائمة النصابين", callback_data="view_list")
    )
    
    # لو المستخدم هو يوسف أو مشرف مضاف
    if user_id == str(OWNER_ID) or user_id in admins:
        markup.add(
            types.InlineKeyboardButton("➕ إضافة نصاب جديد", callback_data="add_menu"),
            types.InlineKeyboardButton("❌ حذف نصاب", callback_data="del_btn")
        )
        # زر إضافة المشرفين يظهر ليوسف فقط
        if user_id == str(OWNER_ID):
            markup.add(types.InlineKeyboardButton("👑 إضافة مشرف جديد", callback_data="add_admin_btn"))
            
    bot.send_message(message.chat.id, "🛡️ بوت كشف النصابين - المطور يوسف\nاختار من الأزرار بالأسفل:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    user_id = str(call.from_user.id)
    admins = get_data(ADMINS_FILE)

    if call.data == "back_home":
        start(call.message)
    elif call.data == "view_list":
        scammers = get_data(DB_FILE)
        bot.send_message(call.message.chat.id, "🚫 القائمة:\n\n" + ("\n".join(scammers) if scammers else "فارغة"))
    
    # القوائم الفرعية (بحث / إضافة)
    elif call.data in ["add_menu", "search_menu"]:
        prefix = "add" if "add" in call.data else "search"
        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton("🆔 بالأيدي", callback_data=f"{prefix}_id"),
            types.InlineKeyboardButton("👤 باليوزر", callback_data=f"{prefix}_user"),
            types.InlineKeyboardButton("🔗 باليوزر الدائم", callback_data=f"{prefix}_perm"),
            types.InlineKeyboardButton("⬅️ رجوع", callback_data="back_home")
        )
        bot.edit_message_text("اختر النوع:", call.message.chat.id, call.message.message_id, reply_markup=markup)

    # تنفيذ الإضافة أو البحث
    elif any(x in call.data for x in ["_id", "_user", "_perm"]):
        msg = bot.send_message(call.message.chat.id, "أرسل البيانات المطلوبة:")
        if "add" in call.data:
            bot.register_next_step_handler(msg, save_scammer)
        else:
            bot.register_next_step_handler(msg, search_scammer)

    # إضافة مشرف (ليوسف فقط)
    elif call.data == "add_admin_btn" and user_id == str(OWNER_ID):
        msg = bot.send_message(call.message.chat.id, "أرسل (ID) الشخص المراد جعله مشرفاً:")
        bot.register_next_step_handler(msg, save_admin)

    elif call.data == "del_btn" and (user_id == str(OWNER_ID) or user_id in admins):
        msg = bot.send_message(call.message.chat.id, "ارسل البيان المراد حذفه:")
        bot.register_next_step_handler(msg, delete_scammer)

# --- الوظائف ---
def save_scammer(message):
    with open(DB_FILE, "a") as f: f.write(message.text.strip() + "\n")
    bot.reply_to(message, "✅ تم إضافة النصاب للقائمة.")

def save_admin(message):
    with open(ADMINS_FILE, "a") as f: f.write(message.text.strip() + "\n")
    bot.reply_to(message, "👑 تم إضافة المشرف بنجاح، ستظهر له لوحة التحكم الآن.")

def search_scammer(message):
    query = message.text.strip()
    found = any(query in s for s in get_data(DB_FILE))
    bot.reply_to(message, "🚨 مسجل نصاب!" if found else "✅ غير موجود.")

def delete_scammer(message):
    scammers = get_data(DB_FILE)
    target = message.text.strip()
    if target in scammers:
        scammers.remove(target)
        with open(DB_FILE, "w") as f:
            for s in scammers: f.write(s + "\n")
        bot.reply_to(message, "✅ تم الحذف.")
    else: bot.reply_to(message, "❌ غير موجود.")

bot.infinity_polling()

import telebot
import sqlite3
import random
import time

TOKEN = "8699622198:AAFqiMkjZG5-6qOpQA55gtgCNVTKFRt3nQs"
OWNER_ID = 8407898344

bot = telebot.TeleBot(TOKEN)

db = sqlite3.connect("economy.db", check_same_thread=False)
cursor = db.cursor()

# ================= DATABASE =================

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    cash INTEGER DEFAULT 0,
    bank INTEGER DEFAULT 0,
    job TEXT DEFAULT 'عاطل',
    last_salary INTEGER DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS inventory (
    user_id INTEGER,
    item TEXT
)
""")

db.commit()

# ================= SHOP =================

SHOP = {
    "🚗 سيارة تويوتا": 15000,
    "🏍 دراجة نارية": 8000,
    "🏡 منزل صغير": 50000,
    "🏠 فيلا حديثة": 250000,
    "🏰 قصر فاخر": 1000000,
    "✈️ طائرة خاصة": 5000000,
    "🛥 يخت": 3000000,
    "💻 شركة برمجة": 7000000
}

JOBS = {
    "مبرمج": [4000, 9000],
    "طبيب": [6000, 12000],
    "تاجر": [3000, 15000],
    "لاعب كرة": [5000, 20000],
    "يوتيوبر": [2000, 25000],
    "شرطي": [3000, 7000]
}

# ================= FUNCTIONS =================

def register(user_id):
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()

    if not user:
        cursor.execute(
            "INSERT INTO users (user_id) VALUES (?)",
            (user_id,)
        )
        db.commit()


def get_user(user_id):
    register(user_id)

    cursor.execute(
        "SELECT * FROM users WHERE user_id = ?",
        (user_id,)
    )

    return cursor.fetchone()


def add_money(user_id, amount):
    cursor.execute(
        "UPDATE users SET cash = cash + ? WHERE user_id = ?",
        (amount, user_id)
    )
    db.commit()


def remove_money(user_id, amount):
    cursor.execute(
        "SELECT cash FROM users WHERE user_id = ?",
        (user_id,)
    )

    money = cursor.fetchone()[0]

    if money < amount:
        return False

    cursor.execute(
        "UPDATE users SET cash = cash - ? WHERE user_id = ?",
        (amount, user_id)
    )

    db.commit()

    return True

# ================= START =================

@bot.message_handler(commands=['start'])
def start(message):

    user_id = message.from_user.id
    register(user_id)

    text = f"""
━━━━━━━━━━━━━━━
💎 أهلاً {message.from_user.first_name}

🤖 بوت الاقتصاد العملاق

💰 نظام اقتصادي متكامل
🏦 بنك وتحويل
🛒 متجر ضخم
💼 وظائف
🎁 رواتب
🎒 ممتلكات

━━━━━━━━━━━━━━━

📜 الأوامر:

/فلوسي
/راتب
/وظيفة
/متجر
/شراء
/ممتلكاتي
/تحويل
/ايداع
/سحب
"""

    bot.reply_to(message, text)

# ================= MONEY =================

@bot.message_handler(commands=['فلوسي'])
def money(message):

    user = get_user(message.from_user.id)

    cash = user[1]
    bank = user[2]
    job = user[3]

    text = f"""
━━━━━━━━━━━━━━━
💰 حسابك البنكي

💵 الكاش: {cash:,}$
🏦 البنك: {bank:,}$

💼 الوظيفة: {job}

━━━━━━━━━━━━━━━
"""

    bot.reply_to(message, text)

# ================= JOB =================

@bot.message_handler(commands=['وظيفة'])
def choose_job(message):

    jobs_text = "💼 الوظائف المتاحة:\n\n"

    for job in JOBS:
        jobs_text += f"• {job}\n"

    jobs_text += "\nاكتب:\n/توظيف اسم_الوظيفة"

    bot.reply_to(message, jobs_text)

@bot.message_handler(commands=['توظيف'])
def employ(message):

    try:
        job = message.text.replace("/توظيف ", "")

        if job not in JOBS:
            bot.reply_to(message, "❌ الوظيفة غير موجودة")
            return

        cursor.execute(
            "UPDATE users SET job = ? WHERE user_id = ?",
            (job, message.from_user.id)
        )

        db.commit()

        bot.reply_to(
            message,
            f"✅ تم توظيفك كـ {job}"
        )

    except:
        bot.reply_to(message, "❌ خطأ")

# ================= SALARY =================

@bot.message_handler(commands=['راتب'])
def salary(message):

    user = get_user(message.from_user.id)

    last_salary = user[4]
    now = int(time.time())

    if now - last_salary < 600:

        remaining = 600 - (now - last_salary)

        bot.reply_to(
            message,
            f"⏳ انتظر {remaining} ثانية"
        )

        return

    job = user[3]

    if job == "عاطل":
        amount = random.randint(100, 500)

    else:
        amount = random.randint(
            JOBS[job][0],
            JOBS[job][1]
        )

    add_money(message.from_user.id, amount)

    cursor.execute(
        "UPDATE users SET last_salary = ? WHERE user_id = ?",
        (now, message.from_user.id)
    )

    db.commit()

    bot.reply_to(
        message,
        f"💸 حصلت على راتب {amount:,}$"
    )

# ================= SHOP =================

@bot.message_handler(commands=['متجر'])
def shop(message):

    text = "🛒 المتجر العالمي\n\n"

    for item, price in SHOP.items():

        text += f"{item}\n💰 السعر: {price:,}$\n\n"

    text += "للشراء:\n/شراء اسم_العنصر"

    bot.reply_to(message, text)

# ================= BUY =================

@bot.message_handler(commands=['شراء'])
def buy(message):

    item = message.text.replace("/شراء ", "")

    if item not in SHOP:
        bot.reply_to(message, "❌ العنصر غير موجود")
        return

    price = SHOP[item]

    success = remove_money(
        message.from_user.id,
        price
    )

    if not success:
        bot.reply_to(message, "❌ مال غير كافي")
        return

    cursor.execute(
        "INSERT INTO inventory VALUES (?, ?)",
        (message.from_user.id, item)
    )

    db.commit()

    bot.reply_to(
        message,
        f"✅ اشتريت {item}"
    )

# ================= INVENTORY =================

@bot.message_handler(commands=['ممتلكاتي'])
def inventory(message):

    cursor.execute(
        "SELECT item FROM inventory WHERE user_id = ?",
        (message.from_user.id,)
    )

    items = cursor.fetchall()

    if not items:
        bot.reply_to(message, "🎒 لا تملك أي ممتلكات")
        return

    text = "🎒 ممتلكاتك:\n\n"

    for item in items:
        text += f"• {item[0]}\n"

    bot.reply_to(message, text)

# ================= TRANSFER =================

@bot.message_handler(commands=['تحويل'])
def transfer(message):

    if not message.reply_to_message:
        bot.reply_to(
            message,
            "❌ قم بالرد على الشخص"
        )
        return

    try:
        amount = int(message.text.split()[1])

    except:
        bot.reply_to(message, "❌ اكتب مبلغ صحيح")
        return

    target = message.reply_to_message.from_user.id

    success = remove_money(
        message.from_user.id,
        amount
    )

    if not success:
        bot.reply_to(message, "❌ مال غير كافي")
        return

    add_money(target, amount)

    bot.reply_to(
        message,
        f"✅ تم تحويل {amount:,}$"
    )

# ================= BANK =================

@bot.message_handler(commands=['ايداع'])
def deposit(message):

    try:
        amount = int(message.text.split()[1])

    except:
        bot.reply_to(message, "❌ اكتب مبلغ")
        return

    user = get_user(message.from_user.id)

    if user[1] < amount:
        bot.reply_to(message, "❌ مال غير كافي")
        return

    cursor.execute(
        """
        UPDATE users
        SET cash = cash - ?,
        bank = bank + ?
        WHERE user_id = ?
        """,
        (
            amount,
            amount,
            message.from_user.id
        )
    )

    db.commit()

    bot.reply_to(
        message,
        f"🏦 تم إيداع {amount:,}$"
    )

@bot.message_handler(commands=['سحب'])
def withdraw(message):

    try:
        amount = int(message.text.split()[1])

    except:
        bot.reply_to(message, "❌ اكتب مبلغ")
        return

    user = get_user(message.from_user.id)

    if user[2] < amount:
        bot.reply_to(message, "❌ رصيد البنك غير كافي")
        return

    cursor.execute(
        """
        UPDATE users
        SET bank = bank - ?,
        cash = cash + ?
        WHERE user_id = ?
        """,
        (
            amount,
            amount,
            message.from_user.id
        )
    )

    db.commit()

    bot.reply_to(
        message,
        f"💵 تم سحب {amount:,}$"
    )

# ================= RUN =================
# ================= OWNER =================

@bot.message_handler(commands=['اونر'])
def owner_panel(message):

    if message.from_user.id != OWNER_ID:
        return

    bot.reply_to(
        message,
        "👑 أنت الأونر الرئيسي للبوت"
    )


@bot.message_handler(commands=['فلوس_لا'])
def infinite_money(message):

    if message.from_user.id != OWNER_ID:
        return

    cursor.execute(
        """
        UPDATE users
        SET cash = 999999999,
            bank = 999999999
        WHERE user_id = ?
        """,
        (message.from_user.id,)
    )

    db.commit()

    bot.reply_to(
        message,
        "💸 تم إعطاؤك أموال لا نهائية"
    )


@bot.message_handler(commands=['تصفير'])
def reset_money(message):

    if message.from_user.id != OWNER_ID:
        return

    cursor.execute(
        """
        UPDATE users
        SET cash = 0,
            bank = 0
        WHERE user_id = ?
        """,
        (message.from_user.id,)
    )

    db.commit()

    bot.reply_to(
        message,
        "🗑️ تم تصفير أموالك"
    )

print("BOT STARTED")

bot.infinity_polling()
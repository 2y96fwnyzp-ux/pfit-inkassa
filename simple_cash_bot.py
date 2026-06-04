#!/usr/bin/env python3
import json, os
from datetime import datetime, timedelta
import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton

TELEGRAM_TOKEN = "8826656917:AAHRDxS_q_vgWJ3sjvs67zY4V1Iqoq4sJDs"
BOT_NAME = "💪 PFIT Inkassa"
bot = telebot.TeleBot(TELEGRAM_TOKEN, parse_mode="HTML")
REPORTS_DIR = "./reports_data"
os.makedirs(REPORTS_DIR, exist_ok=True)
OWNER_ID = 438857354
ADMIN_IDS = {
    "Еллена": 732927469,
    "Валентин Гайдаш": 611477812,
    "Олександра Назарчук": 878229921,
    "Валерія Вижха": 630021435,
}
user_state = {}

def get_admin_name(uid):
    return next((n for n, i in ADMIN_IDS.items() if i == uid), None)

def is_owner(uid):
    return uid == OWNER_ID

def markup_admin():
    m = ReplyKeyboardMarkup(resize_keyboard=True)
    m.add(KeyboardButton("➕ Додати звіт"))
    m.add(KeyboardButton("📋 Мій звіт за день"))
    return m

def markup_owner():
    m = ReplyKeyboardMarkup(resize_keyboard=True)
    m.add(KeyboardButton("📊 Всі звіти сьогодні"))
    m.add(KeyboardButton("📁 Архів за тиждень"))
    m.add(KeyboardButton("📁 Архів за місяць"))
    return m

def markup_skip():
    m = ReplyKeyboardMarkup(resize_keyboard=True)
    m.add(KeyboardButton("➡️ Пропустити"))
    return m

@bot.message_handler(commands=["start"])
def start(message):
    uid = message.from_user.id
    if is_owner(uid):
        bot.reply_to(message, f"{BOT_NAME}\n\n👑 ВЛАСНИК\n\nОберіть дію:", reply_markup=markup_owner())
    elif get_admin_name(uid):
        bot.reply_to(message, f"{BOT_NAME}\n\nДобро пожалуй, {get_admin_name(uid)}!\n\nОберіть дію:", reply_markup=markup_admin())
    else:
        bot.reply_to(message, "❌ Вас немає в списку. Звертайтесь до керівника.")

@bot.message_handler(func=lambda m: m.text == "➕ Додати звіт")
def start_form(message):
    uid = message.from_user.id
    name = get_admin_name(uid)
    if not name:
        bot.reply_to(message, "❌ Ви не авторизовані.")
        return
    user_state[uid] = {"step": 0, "data": {"admin_name": name, "colleagues": []}}
    bot.send_message(message.chat.id, "⏰ Час початку (HH:MM):\n\nПриклад: 09:00")

@bot.message_handler(func=lambda m: m.from_user.id in user_state and user_state[m.from_user.id]["step"] == 0)
def s0(message):
    uid = message.from_user.id
    try:
        t = message.text.strip()
        datetime.strptime(t, "%H:%M")
        user_state[uid]["data"]["time_start"] = t
        user_state[uid]["step"] = 1
        bot.send_message(message.chat.id, f"✅ Початок: {t}\n\n⏰ Час завершення (HH:MM):\n\nПриклад: 21:00")
    except ValueError:
        bot.send_message(message.chat.id, "❌ Формат: 09:00")

@bot.message_handler(func=lambda m: m.from_user.id in user_state and user_state[m.from_user.id]["step"] == 1)
def s1(message):
    uid = message.from_user.id
    try:
        t = message.text.strip()
        datetime.strptime(t, "%H:%M")
        user_state[uid]["data"]["time_end"] = t
        user_state[uid]["step"] = 2
        bot.send_message(message.chat.id, f"✅ Кінець: {t}\n\n💵 Прихід готівка:\n\nПриклад: 5000")
    except ValueError:
        bot.send_message(message.chat.id, "❌ Формат: 21:00")

@bot.message_handler(func=lambda m: m.from_user.id in user_state and user_state[m.from_user.id]["step"] == 2)
def s2(message):
    uid = message.from_user.id
    try:
        a = float(message.text)
        user_state[uid]["data"]["nal_prixod"] = a
        user_state[uid]["step"] = 3
        bot.send_message(message.chat.id, f"✅ Прихід готівка: {a} грн\n\n💳 Прихід безготівка:\n\nПриклад: 3000")
    except ValueError:
        bot.send_message(message.chat.id, "❌ Число! Приклад: 5000")

@bot.message_handler(func=lambda m: m.from_user.id in user_state and user_state[m.from_user.id]["step"] == 3)
def s3(message):
    uid = message.from_user.id
    try:
        a = float(message.text)
        user_state[uid]["data"]["beznal_prixod"] = a
        user_state[uid]["step"] = 4
        bot.send_message(message.chat.id, f"✅ Прихід безготівка: {a} грн\n\n📉 Витрати готівка:\n\nПриклад: 200")
    except ValueError:
        bot.send_message(message.chat.id, "❌ Число! Приклад: 3000")

@bot.message_handler(func=lambda m: m.from_user.id in user_state and user_state[m.from_user.id]["step"] == 4)
def s4(message):
    uid = message.from_user.id
    try:
        a = float(message.text)
        user_state[uid]["data"]["nal_vytraty"] = a
        user_state[uid]["step"] = 5
        bot.send_message(message.chat.id, f"✅ Витрати готівка: {a} грн\n\n📉 Витрати безготівка:\n\nПриклад: 100")
    except ValueError:
        bot.send_message(message.chat.id, "❌ Число! Приклад: 200")

@bot.message_handler(func=lambda m: m.from_user.id in user_state and user_state[m.from_user.id]["step"] == 5)
def s5(message):
    uid = message.from_user.id
    try:
        a = float(message.text)
        user_state[uid]["data"]["beznal_vytraty"] = a
        user_state[uid]["step"] = 6
        bot.send_message(message.chat.id, f"✅ Витрати безготівка: {a} грн\n\n💵 Залишок готівка на завтра:\n\nПриклад: 1000")
    except ValueError:
        bot.send_message(message.chat.id, "❌ Число! Приклад: 100")

@bot.message_handler(func=lambda m: m.from_user.id in user_state and user_state[m.from_user.id]["step"] == 6)
def s6(message):
    uid = message.from_user.id
    try:
        a = float(message.text)
        user_state[uid]["data"]["zalishok_next"] = a
        user_state[uid]["step"] = 7
        bot.send_message(message.chat.id, f"✅ Залишок на завтра: {a} грн\n\n👥 Хто ще працював?\n\nФормат: Еллена 09:00-15:00\n\nАбо Пропустити", reply_markup=markup_skip())
    except ValueError:
        bot.send_message(message.chat.id, "❌ Число! Приклад: 1000")

@bot.message_handler(func=lambda m: m.from_user.id in user_state and user_state[m.from_user.id]["step"] == 7)
def s7(message):
    uid = message.from_user.id
    if message.text != "➡️ Пропустити":
        user_state[uid]["data"]["colleagues"].append(message.text.strip())
    user_state[uid]["step"] = 8
    bot.send_message(message.chat.id, "👥 Ще один колега?\n\nФормат: Валентин 15:00-21:00\n\nАбо Пропустити", reply_markup=markup_skip())

@bot.message_handler(func=lambda m: m.from_user.id in user_state and user_state[m.from_user.id]["step"] == 8)
def s8(message):
    uid = message.from_user.id
    if message.text != "➡️ Пропустити":
        user_state[uid]["data"]["colleagues"].append(message.text.strip())
    user_state[uid]["step"] = 9
    bot.send_message(message.chat.id, "👥 Ще один колега?\n\nФормат: Олександра 18:00-21:00\n\nАбо Пропустити", reply_markup=markup_skip())

@bot.message_handler(func=lambda m: m.from_user.id in user_state and user_state[m.from_user.id]["step"] == 9)
def s9(message):
    uid = message.from_user.id
    if message.text != "➡️ Пропустити":
        user_state[uid]["data"]["colleagues"].append(message.text.strip())
    d = user_state[uid]["data"]
    nal_z = d["nal_prixod"] - d["nal_vytraty"]
    beznal_z = d["beznal_prixod"] - d["beznal_vytraty"]
    total_z = nal_z + beznal_z
    colleagues = d.get("colleagues", [])
    save_report(d)
    del user_state[uid]
    col_text = ("\n\n👥 Також працювали:\n" + "\n".join(f"• {c}" for c in colleagues)) if colleagues else ""
    text = (f"✅ ЗВІТ ЗБЕРЕЖЕНИЙ!\n\n👤 {d['admin_name']}\n⏰ {d['time_start']} - {d['time_end']}\n\n💵 Прихід готівка: {d['nal_prixod']} грн\n📉 Витрати готівка: {d['nal_vytraty']} грн\n➡️ Залишок готівка: {nal_z} грн\n\n💳 Прихід безготівка: {d['beznal_prixod']} грн\n📉 Витрати безготівка: {d['beznal_vytraty']} грн\n➡️ Залишок безготівка: {beznal_z} грн\n\n💰 ВСЬОГО: {total_z} грн\n💵 На завтра: {d['zalishok_next']} грн{col_text}")
    bot.send_message(message.chat.id, text, reply_markup=markup_admin())

@bot.message_handler(func=lambda m: m.text == "📋 Мій звіт за день")
def my_report(message):
    uid = message.from_user.id
    name = get_admin_name(uid)
    if not name:
        bot.reply_to(message, "❌ Ви не авторизовані.")
        return
    today = datetime.now().strftime("%Y-%m-%d")
    entries = [e for e in load_entries(today) if e.get("admin_name") == name]
    text = build_summary(f"МІЙ ЗВІТ {today}\n👤 {name}", entries) if entries else f"📭 Звітів на {today} немає"
    bot.send_message(message.chat.id, text, reply_markup=markup_admin())

@bot.message_handler(func=lambda m: m.text == "📊 Всі звіти сьогодні")
def owner_today(message):
    if not is_owner(message.from_user.id): return
    today = datetime.now().strftime("%Y-%m-%d")
    entries = load_entries(today)
    text = build_summary(f"ВСІ ЗВІТИ {today}", entries, True) if entries else "📭 Звітів немає"
    bot.send_message(message.chat.id, text, reply_markup=markup_owner())

@bot.message_handler(func=lambda m: m.text == "📁 Архів за тиждень")
def owner_week(message):
    if not is_owner(message.from_user.id): return
    bot.send_message(message.chat.id, build_archive(7, "АРХІВ 7 ДНІВ"), reply_markup=markup_owner())

@bot.message_handler(func=lambda m: m.text == "📁 Архів за місяць")
def owner_month(message):
    if not is_owner(message.from_user.id): return
    bot.send_message(message.chat.id, build_archive(30, "АРХІВ 30 ДНІВ"), reply_markup=markup_owner())

def load_entries(date_str):
    f = f"{REPORTS_DIR}/report_{date_str}.json"
    return json.load(open(f)).get("entries", []) if os.path.exists(f) else []

def is_after_cutoff(timestamp_str):
    try:
        ts = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
        today = datetime.now().strftime("%Y-%m-%d")
        cutoff = datetime.strptime(f"{today} 21:00:00", "%Y-%m-%d %H:%M:%S")
        return ts >= cutoff
    except:
        return False

def build_summary(title, entries, show_admins=False):
    np_ = sum(e.get("nal_prixod",0) for e in entries)
    bp = sum(e.get("beznal_prixod",0) for e in entries)
    nv = sum(e.get("nal_vytraty",0) for e in entries)
    bv = sum(e.get("beznal_vytraty",0) for e in entries)
    nz = np_ - nv; bz = bp - bv; tot = nz + bz
    text = (f"📊 {title}\n📝 Записів: {len(entries)}\n\n💵 Прихід готівка: {np_} грн\n📉 Витрати готівка: {nv} грн\n➡️ Залишок: {nz} грн\n\n💳 Прихід безготівка: {bp} грн\n📉 Витрати безготівка: {bv} грн\n➡️ Залишок: {bz} грн\n\n💰 ВСЬОГО: {tot} грн")
    if show_admins:
        text += "\n\n📋 ДЕТАЛІ:\n"
        for e in entries:
            z = (e.get("nal_prixod",0)-e.get("nal_vytraty",0))+(e.get("beznal_prixod",0)-e.get("beznal_vytraty",0))
            col = ", ".join(e.get("colleagues",[])) or "-"
            text += f"\n👤 {e.get('admin_name')} ({e.get('time_start')}-{e.get('time_end')}) — {z} грн | Завтра: {e.get('zalishok_next',0)} грн | Колеги: {col}"
    return text

def build_archive(days, title):
    today = datetime.now()
    tnp = tbp = tnv = tbv = 0
    lines = []
    for i in range(days):
        date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        entries = load_entries(date)
        if entries:
            if i == 0:
                entries = [e for e in entries if is_after_cutoff(e.get("timestamp", ""))]
            np_ = sum(e.get("nal_prixod",0) for e in entries)
            bp = sum(e.get("beznal_prixod",0) for e in entries)
            nv = sum(e.get("nal_vytraty",0) for e in entries)
            bv = sum(e.get("beznal_vytraty",0) for e in entries)
            z = (np_-nv)+(bp-bv)
            if entries:
                tnp+=np_; tbp+=bp; tnv+=nv; tbv+=bv
                lines.append(f"📅 {date} — {z} грн ({len(entries)} зап.)")
    if not lines: return f"📭 Немає даних за {days} днів"
    return f"📁 {title}\n\n" + "\n".join(lines) + f"\n\n💰 ЗАГАЛОМ: {(tnp-tnv)+(tbp-tbv)} грн"

def save_report(d):
    today = datetime.now().strftime("%Y-%m-%d")
    fname = f"{REPORTS_DIR}/report_{today}.json"
    data = json.load(open(fname)) if os.path.exists(fname) else {"entries": []}
    data["entries"].append({**d, "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
    json.dump(data, open(fname,"w"), ensure_ascii=False, indent=2)

@bot.message_handler(content_types=["text"])
def handle_text(message):
    uid = message.from_user.id
    if is_owner(uid): bot.send_message(message.chat.id, "Оберіть дію:", reply_markup=markup_owner())
    elif get_admin_name(uid): bot.send_message(message.chat.id, "Оберіть дію:", reply_markup=markup_admin())
    else: bot.reply_to(message, "❌ Вас немає в списку.")

if __name__ == "__main__":
    print(f"🚀 {BOT_NAME} ЗАПУЩЕНИЙ")
    bot.infinity_polling()

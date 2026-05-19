import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes, ConversationHandler

# ============================================================
# O'ZGARTIRING: TOKEN VA ADMIN ID
# ============================================================
TOKEN = "8763157352:AAG0DIHSXFtyQdrNrUvJnfgwfXw3qf-qwxo"
ADMIN_ID = 410741927  # Bu yerga o'z Telegram ID ingizni yozing
# ============================================================

logging.basicConfig(level=logging.INFO)

# ============================================================
# TOVARLAR — o'zgartirish oson!
# ============================================================
PRODUCTS = {
    "🔧 Xizmat": [
        {"name": "Kartridj zapravka (qora)", "price": "35 000 so'm", "icon": "🖨"},
        {"name": "Kartridj zapravka (rangli)", "price": "55 000 so'm", "icon": "🎨"},
        {"name": "Kartridj almashtirish", "price": "80 000 so'm", "icon": "🔄"},
        {"name": "Printer texnik ko'rik", "price": "50 000 so'm", "icon": "🛠"},
    ],
    "🧴 Tozalik vositalari": [
        {"name": "Fairy suyuq sabun 500ml", "price": "12 000 so'm", "icon": "🫧"},
        {"name": "Domestos 750ml", "price": "15 000 so'm", "icon": "🧼"},
        {"name": "Dezinfeksiya sprey 500ml", "price": "18 000 so'm", "icon": "💧"},
        {"name": "Qo'l yuvish sabuni 1L", "price": "10 000 so'm", "icon": "🤲"},
        {"name": "Oyna tozalagich 500ml", "price": "9 000 so'm", "icon": "🪟"},
    ],
    "📎 Konseleriya": [
        {"name": "A4 qog'oz (500 varaq)", "price": "45 000 so'm", "icon": "📄"},
        {"name": "Ruchka (quti, 50 ta)", "price": "25 000 so'm", "icon": "🖊"},
        {"name": "Skotch (katta)", "price": "6 000 so'm", "icon": "📦"},
        {"name": "Stepler + skrepka", "price": "20 000 so'm", "icon": "📌"},
        {"name": "Fayl papka (10 ta)", "price": "8 000 so'm", "icon": "🗂"},
    ],
    "📦 Boshqa": [
        {"name": "Axlat qoplari (100 ta)", "price": "12 000 so'm", "icon": "🗑"},
        {"name": "Qog'oz sochiq (10 ta)", "price": "30 000 so'm", "icon": "🧻"},
        {"name": "Idish yuvish vositasi 1L", "price": "14 000 so'm", "icon": "🍽"},
    ],
}
# ============================================================

ASK_NAME, ASK_PHONE, ASK_ADDRESS, ASK_COMMENT = range(4)

user_orders = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    keyboard = [[InlineKeyboardButton(cat, callback_data=f"cat:{cat}")] for cat in PRODUCTS]
    keyboard.append([InlineKeyboardButton("🛒 Savatim", callback_data="basket")])
    await update.message.reply_text(
        "👋 *Tezkor Ofis Xizmati botiga xush kelibsiz!*\n\n"
        "Ofis va biznes markazlar uchun:\n"
        "• Kartridj zapravka\n"
        "• Tozalik vositalari\n"
        "• Konseleriya mahsulotlari\n\n"
        "Kategoriyani tanlang 👇",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def show_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    cat = query.data.split(":", 1)[1]
    products = PRODUCTS.get(cat, [])
    keyboard = []
    for i, p in enumerate(products):
        keyboard.append([InlineKeyboardButton(
            f"{p['icon']} {p['name']} — {p['price']}",
            callback_data=f"add:{cat}:{i}"
        )])
    keyboard.append([InlineKeyboardButton("⬅️ Orqaga", callback_data="back")])
    keyboard.append([InlineKeyboardButton("🛒 Savatim", callback_data="basket")])
    await query.edit_message_text(
        f"*{cat}*\n\nTovarni tanlang:",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def add_to_basket(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    _, cat, idx = query.data.split(":", 2)
    product = PRODUCTS[cat][int(idx)]
    basket = context.user_data.setdefault("basket", [])
    basket.append({"cat": cat, "name": product["name"], "price": product["price"], "icon": product["icon"]})
    keyboard = [
        [InlineKeyboardButton("🛒 Savatni ko'rish", callback_data="basket")],
        [InlineKeyboardButton("➕ Yana qo'shish", callback_data="back")],
    ]
    await query.edit_message_text(
        f"✅ *{product['icon']} {product['name']}* savatga qo'shildi!\n\nJami: {len(basket)} ta tovar",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def show_basket(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    basket = context.user_data.get("basket", [])
    if not basket:
        await query.edit_message_text(
            "🛒 Savat bo'sh!\n\nTovar tanlang.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Orqaga", callback_data="back")]])
        )
        return
    text = "🛒 *Savatingiz:*\n\n"
    for i, item in enumerate(basket, 1):
        text += f"{i}. {item['icon']} {item['name']} — {item['price']}\n"
    keyboard = [
        [InlineKeyboardButton("✅ Buyurtma berish", callback_data="order")],
        [InlineKeyboardButton("🗑 Savatni tozalash", callback_data="clear")],
        [InlineKeyboardButton("⬅️ Orqaga", callback_data="back")],
    ]
    await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

async def clear_basket(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data["basket"] = []
    await query.edit_message_text(
        "🗑 Savat tozalandi.",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Bosh menyu", callback_data="back")]])
    )

async def back_to_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = [[InlineKeyboardButton(cat, callback_data=f"cat:{cat}")] for cat in PRODUCTS]
    keyboard.append([InlineKeyboardButton("🛒 Savatim", callback_data="basket")])
    await query.edit_message_text(
        "Kategoriyani tanlang 👇",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def start_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("📝 Ismingizni yozing (ism va familiya):")
    return ASK_NAME

async def ask_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text
    await update.message.reply_text("📱 Telefon raqamingizni yozing:")
    return ASK_PHONE

async def ask_address(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["phone"] = update.message.text
    await update.message.reply_text("📍 Manzilni yozing (ko'cha, bino, ofis):")
    return ASK_ADDRESS

async def ask_comment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["address"] = update.message.text
    await update.message.reply_text("💬 Qo'shimcha izoh (shart emas, bo'lmasa — yozing: yo'q):")
    return ASK_COMMENT

async def finish_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["comment"] = update.message.text
    basket = context.user_data.get("basket", [])
    name = context.user_data.get("name")
    phone = context.user_data.get("phone")
    address = context.user_data.get("address")
    comment = context.user_data.get("comment")

    items_text = "\n".join([f"  {i+1}. {item['icon']} {item['name']} — {item['price']}" for i, item in enumerate(basket)])

    admin_msg = (
        f"🔔 *YANGI BUYURTMA!*\n\n"
        f"👤 Ism: {name}\n"
        f"📱 Telefon: {phone}\n"
        f"📍 Manzil: {address}\n"
        f"💬 Izoh: {comment}\n\n"
        f"🛒 *Tovarlar:*\n{items_text}"
    )
    await context.bot.send_message(ADMIN_ID, admin_msg, parse_mode="Markdown")

    await update.message.reply_text(
        f"✅ *Buyurtmangiz qabul qilindi!*\n\n"
        f"Tez orada siz bilan bog'lanamiz.\n"
        f"📱 Telefon: +998 90 123 45 67\n\n"
        f"Rahmat! 🙏",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Bosh menyu", callback_data="back")]])
    )
    context.user_data["basket"] = []
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Bekor qilindi. /start bosing.")
    return ConversationHandler.END

import asyncio

def main():
    import sys
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    app = Application.builder().token(TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(start_order, pattern="^order$")],
        states={
            ASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_phone)],
            ASK_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_address)],
            ASK_ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_comment)],
            ASK_COMMENT: [MessageHandler(filters.TEXT & ~filters.COMMAND, finish_order)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(show_category, pattern="^cat:"))
    app.add_handler(CallbackQueryHandler(add_to_basket, pattern="^add:"))
    app.add_handler(CallbackQueryHandler(show_basket, pattern="^basket$"))
    app.add_handler(CallbackQueryHandler(clear_basket, pattern="^clear$"))
    app.add_handler(CallbackQueryHandler(back_to_menu, pattern="^back$"))

    print("Bot ishga tushdi!")
    app.run_polling()

if __name__ == "__main__":
    main()

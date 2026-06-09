#!/usr/bin/env python3
"""
INEXMED.SHOP/LONGEVITY — Telegram Bot
Прогрев + каталог пептидов + уведомления владельцу в Telegram
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes, ConversationHandler
)

# ─── КОНФИГ ───────────────────────────────────────────────────────────────────
BOT_TOKEN = "8905009679:AAFpDCromlyKOS35GvfZpezfMFRLBK095As"
OWNER_CHAT_ID = 5403839852  # Твой Telegram ID — сюда придут заявки
SITE_URL = "https://inexmed.shop/peptides"

# ─── КАТАЛОГ ПРОДУКТОВ ────────────────────────────────────────────────────────
PRODUCTS = {
    "bpc_tb500": {
        "name": "BPC-157 + TB-500",
        "dose": "20 мг + 20 мг / 3 мл · шприц-ручка",
        "price": "998 ₾",
        "desc": (
            "⚡️ *Легендарный стек восстановления*\n\n"
            "Любимый у атлетов и биохакеров по всему миру.\n\n"
            "✅ Восстановление суставов, связок и тканей\n"
            "✅ Ускорение заживления травм\n"
            "✅ Противовоспалительный эффект\n"
            "✅ Улучшение сна и настроения\n\n"
            "🏷 Цена: *998 ₾*"
        ),
        "badge": "⭐️ Хит"
    },
    "epitalon": {
        "name": "Epitalon",
        "dose": "20 мг / 3 мл · шприц-ручка",
        "price": "555 ₾",
        "desc": (
            "🧬 *Пептид долголетия*\n\n"
            "Разработан российскими учёными, изучается 40+ лет.\n\n"
            "✅ Удлинение теломер — замедление старения клеток\n"
            "✅ Нормализация циркадных ритмов и сна\n"
            "✅ Иммуномодуляция\n"
            "✅ Антиоксидантная защита\n\n"
            "🏷 Цена: *555 ₾*"
        ),
        "badge": "🕰 Антивозраст"
    },
    "retatrutide": {
        "name": "Retatrutide",
        "dose": "30 мг / шприц-ручка",
        "price": "2 003 ₾",
        "desc": (
            "🔥 *Следующее поколение после Ozempic*\n\n"
            "Тройной агонист GLP-1/GIP/глюкагона — мощнейший инструмент.\n\n"
            "✅ Снижение веса (клинически до -24% за 48 недель)\n"
            "✅ Нормализация метаболизма\n"
            "✅ Снижение аппетита\n"
            "✅ Кардиопротективный эффект\n\n"
            "🏷 Цена: *2 003 ₾*"
        ),
        "badge": "⚖️ Вес & метаболизм"
    },
    "glow": {
        "name": "GLOW Stack",
        "dose": "GHK-Cu 44мг / TB-500 11мг / BPC-157 11мг · 3 мл",
        "price": "1 065 ₾",
        "desc": (
            "✨ *Авторский стек для красоты*\n\n"
            "Три пептида в одной ручке — синергия для кожи и восстановления.\n\n"
            "✅ Видимое улучшение кожи лица и тела\n"
            "✅ Стимуляция роста волос\n"
            "✅ Регенерация и восстановление\n"
            "✅ Антиоксидантная защита\n\n"
            "🏷 Цена: *1 065 ₾*"
        ),
        "badge": "💎 Красота & кожа"
    },
    "nad": {
        "name": "NAD+ Vaion",
        "dose": "1000 мг · 20 доз · шприц-ручка",
        "price": "2 505 ₾",
        "desc": (
            "⚡️ *Клеточная энергия*\n\n"
            "20 доз в одной ручке — удобный месячный курс.\n\n"
            "✅ Митохондриальная функция и энергия\n"
            "✅ Когнитивный подъём, ясность мышления\n"
            "✅ Антивозрастное действие на клеточном уровне\n"
            "✅ Защита ДНК\n\n"
            "🏷 Цена: *2 505 ₾*"
        ),
        "badge": "🔋 Энергия"
    },
    "mots_c": {
        "name": "MOTS-C",
        "dose": "30 мг / 3 мл · шприц-ручка",
        "price": "960 ₾",
        "desc": (
            "🧪 *Митохондриальный пептид*\n\n"
            "Пептид из митохондриальной ДНК — редкость на рынке.\n\n"
            "✅ Чувствительность к инсулину\n"
            "✅ Метаболизм и жиросжигание\n"
            "✅ Физическая выносливость\n"
            "✅ Противовоспалительное действие\n\n"
            "🏷 Цена: *960 ₾*"
        ),
        "badge": "🧬 Митохондрии"
    },
    "amino_mq": {
        "name": "5-Amino-1MQ",
        "dose": "100 мг / 3 мл · шприц-ручка",
        "price": "1 425 ₾",
        "desc": (
            "🔬 *Ингибитор NNMT*\n\n"
            "Один из самых интересных метаболических пептидов.\n\n"
            "✅ Жиросжигание без потери мышц\n"
            "✅ Чувствительность к инсулину\n"
            "✅ Энергообмен\n"
            "✅ Синергия с другими пептидами\n\n"
            "🏷 Цена: *1 425 ₾*"
        ),
        "badge": "⚖️ Метаболизм"
    },
    "ghk_cu": {
        "name": "GHK-CU",
        "dose": "100 мг / 3 мл · шприц-ручка",
        "price": "615 ₾",
        "desc": (
            "💫 *Медный трипептид*\n\n"
            "Один из самых изученных косметических пептидов.\n\n"
            "✅ Синтез коллагена и эластина\n"
            "✅ Регенерация кожи\n"
            "✅ Рост волос\n"
            "✅ Заживление ран\n\n"
            "🏷 Цена: *615 ₾*"
        ),
        "badge": "🌿 Кожа & волосы"
    },
    "ss31": {
        "name": "SS-31",
        "dose": "50 мг / 3 мл · шприц-ручка",
        "price": "585 ₾",
        "desc": (
            "⚡️ *Митохондриальный антиоксидант*\n\n"
            "Защищает митохондрии от окислительного стресса.\n\n"
            "✅ Кардиопротекция\n"
            "✅ Нейропротекция\n"
            "✅ Антивозрастной эффект\n"
            "✅ Восстановление после нагрузок\n\n"
            "🏷 Цена: *585 ₾*"
        ),
        "badge": "🛡 Защита клеток"
    },
    "ll37": {
        "name": "LL-37",
        "dose": "10 мг / 3 мл · шприц-ручка",
        "price": "675 ₾",
        "desc": (
            "🦠 *Антимикробный пептид*\n\n"
            "Природный иммунный пептид человека.\n\n"
            "✅ Иммунная защита\n"
            "✅ Противовоспалительное действие\n"
            "✅ Антибактериальный эффект\n"
            "✅ Заживление ран\n\n"
            "🏷 Цена: *675 ₾*"
        ),
        "badge": "🛡 Иммунитет"
    },
    "somatomedin": {
        "name": "Somatomedin",
        "dose": "15 мг / 3 мл · шприц-ручка",
        "price": "1 350 ₾",
        "desc": (
            "💪 *IGF-1 агонист*\n\n"
            "Мощный анаболический и регенеративный пептид.\n\n"
            "✅ Рост и восстановление мышц\n"
            "✅ Жиросжигание\n"
            "✅ Восстановление тканей\n"
            "✅ Антивозрастной эффект\n\n"
            "🏷 Цена: *1 350 ₾*"
        ),
        "badge": "💪 Анаболизм"
    },
    "bpc_kpv": {
        "name": "BPC-157 + KPV",
        "dose": "20 + 20 мг / 3 мл · шприц-ручка",
        "price": "638 ₾",
        "desc": (
            "🌿 *Противовоспалительный стек*\n\n"
            "BPC-157 + противовоспалительный пептид KPV.\n\n"
            "✅ Мощное противовоспалительное действие\n"
            "✅ Здоровье кишечника (IBS, IBD)\n"
            "✅ Восстановление тканей\n"
            "✅ Нейропротекция\n\n"
            "🏷 Цена: *638 ₾*"
        ),
        "badge": "🌿 Воспаление & кишечник"
    },
}

# ─── СОСТОЯНИЯ ────────────────────────────────────────────────────────────────
CHOOSING_GOAL, CHOOSING_PRODUCT, ORDERING, GET_NAME, GET_PHONE = range(5)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ─── КЛАВИАТУРЫ ───────────────────────────────────────────────────────────────

def main_menu_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🧬 Каталог пептидов", callback_data="catalog")],
        [InlineKeyboardButton("🎯 Подобрать под мою цель", callback_data="goals")],
        [InlineKeyboardButton("🌐 Наш сайт", url=SITE_URL)],
        [InlineKeyboardButton("💬 Задать вопрос", callback_data="question")],
    ])


def catalog_keyboard():
    buttons = []
    row = []
    for key, p in PRODUCTS.items():
        row.append(InlineKeyboardButton(
            f"{p['badge']} {p['name']}", callback_data=f"product_{key}"
        ))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("◀️ Назад", callback_data="main_menu")])
    return InlineKeyboardMarkup(buttons)


def goals_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔥 Сбросить вес", callback_data="goal_weight")],
        [InlineKeyboardButton("⚡️ Энергия и молодость", callback_data="goal_energy")],
        [InlineKeyboardButton("💪 Восстановление и спорт", callback_data="goal_sport")],
        [InlineKeyboardButton("✨ Кожа и красота", callback_data="goal_beauty")],
        [InlineKeyboardButton("🧠 Когниция и продуктивность", callback_data="goal_brain")],
        [InlineKeyboardButton("◀️ Назад", callback_data="main_menu")],
    ])


def product_keyboard(product_key: str):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛒 Заказать", callback_data=f"order_{product_key}")],
        [InlineKeyboardButton("◀️ К каталогу", callback_data="catalog")],
    ])


def order_confirm_keyboard(product_key: str):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Подтвердить заказ", callback_data=f"confirm_{product_key}")],
        [InlineKeyboardButton("◀️ Назад", callback_data=f"product_{product_key}")],
    ])


# ─── ХЭНДЛЕРЫ ─────────────────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    name = user.first_name or "друг"

    text = (
        f"Привет, {name} 👋\n\n"
        "Добро пожаловать в *INEXMED Longevity* — пептидная терапия нового поколения в Тбилиси.\n\n"
        "🧬 Клинически изученные пептиды в удобном формате шприц-ручек.\n"
        "Никаких порошков и расчётов — просто вводишь и чувствуешь результат.\n\n"
        "С чего начнём?"
    )

    await update.message.reply_text(
        text,
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard()
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "main_menu":
        await query.edit_message_text(
            "Чем могу помочь?",
            reply_markup=main_menu_keyboard()
        )

    elif data == "catalog":
        await query.edit_message_text(
            "📋 *Весь каталог*\n\nВыбери пептид чтобы узнать подробнее:",
            parse_mode="Markdown",
            reply_markup=catalog_keyboard()
        )

    elif data.startswith("product_"):
        key = data.replace("product_", "")
        if key in PRODUCTS:
            p = PRODUCTS[key]
            text = f"*{p['name']}*\n_{p['dose']}_\n\n{p['desc']}"
            await query.edit_message_text(
                text,
                parse_mode="Markdown",
                reply_markup=product_keyboard(key)
            )

    elif data == "goals":
        await query.edit_message_text(
            "🎯 *Подбор по цели*\n\nЧто для тебя сейчас важнее всего?",
            parse_mode="Markdown",
            reply_markup=goals_keyboard()
        )

    elif data == "goal_weight":
        text = (
            "⚖️ *Снижение веса — рекомендуемые протоколы:*\n\n"
            "🥇 *Retatrutide* — 2 003 ₾\n"
            "Тройной GLP-1 агонист, следующее поколение после Ozempic.\n\n"
            "🥈 *5-Amino-1MQ* — 1 425 ₾\n"
            "Жиросжигание без потери мышц.\n\n"
            "🥉 *MOTS-C* — 960 ₾\n"
            "Улучшает чувствительность к инсулину.\n\n"
            "💡 Лучший результат — комбо Retatrutide + MOTS-C."
        )
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🛒 Retatrutide", callback_data="order_retatrutide")],
            [InlineKeyboardButton("🛒 5-Amino-1MQ", callback_data="order_amino_mq")],
            [InlineKeyboardButton("💬 Хочу консультацию", callback_data="question")],
            [InlineKeyboardButton("◀️ Назад", callback_data="goals")],
        ])
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=keyboard)

    elif data == "goal_energy":
        text = (
            "⚡️ *Энергия и замедление старения:*\n\n"
            "🥇 *NAD+ Vaion* — 2 505 ₾\n"
            "Клеточная энергия, митохондрии, когниция.\n\n"
            "🥈 *Epitalon* — 555 ₾\n"
            "Теломеры, сон, иммунитет.\n\n"
            "🥉 *SS-31* — 585 ₾\n"
            "Защита митохондрий от окислительного стресса.\n\n"
            "💡 Стек мечты: NAD+ + Epitalon + SS-31"
        )
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🛒 NAD+ Vaion", callback_data="order_nad")],
            [InlineKeyboardButton("🛒 Epitalon", callback_data="order_epitalon")],
            [InlineKeyboardButton("💬 Хочу консультацию", callback_data="question")],
            [InlineKeyboardButton("◀️ Назад", callback_data="goals")],
        ])
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=keyboard)

    elif data == "goal_sport":
        text = (
            "💪 *Восстановление и спорт:*\n\n"
            "🥇 *BPC-157 + TB-500* — 998 ₾\n"
            "Легендарный стек. Суставы, связки, мышцы.\n\n"
            "🥈 *Somatomedin* — 1 350 ₾\n"
            "Рост мышц, жиросжигание, восстановление.\n\n"
            "🥉 *MOTS-C* — 960 ₾\n"
            "Выносливость и энергообмен.\n\n"
            "💡 Для атлетов: BPC+TB500 + Somatomedin."
        )
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🛒 BPC-157 + TB-500", callback_data="order_bpc_tb500")],
            [InlineKeyboardButton("🛒 Somatomedin", callback_data="order_somatomedin")],
            [InlineKeyboardButton("💬 Хочу консультацию", callback_data="question")],
            [InlineKeyboardButton("◀️ Назад", callback_data="goals")],
        ])
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=keyboard)

    elif data == "goal_beauty":
        text = (
            "✨ *Кожа и красота:*\n\n"
            "🥇 *GLOW Stack* — 1 065 ₾\n"
            "GHK-Cu + TB-500 + BPC-157. Видимый эффект с первого курса.\n\n"
            "🥈 *GHK-CU* — 615 ₾\n"
            "Коллаген, эластин, рост волос.\n\n"
            "🥉 *Epitalon* — 555 ₾\n"
            "Клеточное омоложение изнутри.\n\n"
            "💡 Максимум для кожи: GLOW + Epitalon."
        )
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🛒 GLOW Stack", callback_data="order_glow")],
            [InlineKeyboardButton("🛒 GHK-CU", callback_data="order_ghk_cu")],
            [InlineKeyboardButton("💬 Хочу консультацию", callback_data="question")],
            [InlineKeyboardButton("◀️ Назад", callback_data="goals")],
        ])
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=keyboard)

    elif data == "goal_brain":
        text = (
            "🧠 *Когниция и продуктивность:*\n\n"
            "🥇 *NAD+ Vaion* — 2 505 ₾\n"
            "Ясность мышления, энергия мозга, нейропротекция.\n\n"
            "🥈 *SS-31* — 585 ₾\n"
            "Нейропротекция и митохондриальная поддержка.\n\n"
            "🥉 *Epitalon* — 555 ₾\n"
            "Качество сна и восстановление.\n\n"
            "💡 Для продуктивности: NAD+ + SS-31."
        )
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🛒 NAD+ Vaion", callback_data="order_nad")],
            [InlineKeyboardButton("🛒 SS-31", callback_data="order_ss31")],
            [InlineKeyboardButton("💬 Хочу консультацию", callback_data="question")],
            [InlineKeyboardButton("◀️ Назад", callback_data="goals")],
        ])
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=keyboard)

    elif data == "question":
        await query.edit_message_text(
            "💬 *Бесплатная консультация*\n\n"
            "Напиши свой вопрос прямо здесь — я передам его специалисту и вам ответят в ближайшее время.\n\n"
            "Или посмотри весь каталог на нашем сайте 👇",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🌐 Сайт inexmed.shop/peptides", url=SITE_URL)],
                [InlineKeyboardButton("◀️ Назад", callback_data="main_menu")],
            ])
        )

    elif data.startswith("order_"):
        key = data.replace("order_", "")
        if key in PRODUCTS:
            p = PRODUCTS[key]
            context.user_data["order_product"] = key
            text = (
                f"🛒 *Оформление заказа*\n\n"
                f"Продукт: *{p['name']}*\n"
                f"Дозировка: _{p['dose']}_\n"
                f"Стоимость: *{p['price']}*\n\n"
                f"Подтверди заказ — мы свяжемся с тобой для уточнения деталей."
            )
            await query.edit_message_text(
                text,
                parse_mode="Markdown",
                reply_markup=order_confirm_keyboard(key)
            )

    elif data.startswith("confirm_"):
        key = data.replace("confirm_", "")
        context.user_data["order_product"] = key
        await query.edit_message_text(
            "Отлично! Как тебя зовут?"
        )
        return GET_NAME

    return ConversationHandler.END


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["order_name"] = update.message.text
    await update.message.reply_text(
        "📞 Напиши номер телефона или Telegram username для связи:"
    )
    return GET_PHONE


async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.text
    name = context.user_data.get("order_name", "—")
    product_key = context.user_data.get("order_product", "—")
    product = PRODUCTS.get(product_key, {})
    user = update.effective_user

    product_name = product.get("name", product_key)
    product_price = product.get("price", "—")
    tg_username = f"@{user.username}" if user.username else f"tg://user?id={user.id}"

    # ── Подтверждение покупателю ──
    await update.message.reply_text(
        f"✅ *Заказ принят!*\n\n"
        f"Продукт: *{product_name}*\n"
        f"Стоимость: *{product_price}*\n\n"
        f"Мы свяжемся с тобой в ближайшее время для подтверждения и оплаты.",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🌐 Весь каталог", url=SITE_URL)],
            [InlineKeyboardButton("🏠 В главное меню", callback_data="main_menu")],
        ])
    )

    # ── Уведомление владельцу в Telegram ──
    order_text = (
        f"🔔 *НОВЫЙ ЗАКАЗ — INEXMED Longevity*\n\n"
        f"👤 Имя: {name}\n"
        f"📞 Контакт: {phone}\n"
        f"🔗 Telegram: {tg_username}\n\n"
        f"🧬 Продукт: *{product_name}*\n"
        f"💰 Сумма: *{product_price}*\n\n"
        f"⏰ Нужно связаться и подтвердить заказ!"
    )

    try:
        await context.bot.send_message(
            chat_id=OWNER_CHAT_ID,
            text=order_text,
            parse_mode="Markdown"
        )
        logger.info(f"Order notification sent to owner: {product_name} from {name}")
    except Exception as e:
        logger.error(f"Failed to send notification to owner: {e}")

    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Окей, отменено.",
        reply_markup=main_menu_keyboard()
    )
    return ConversationHandler.END


async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Используй меню ниже 👇",
        reply_markup=main_menu_keyboard()
    )


# ─── ЗАПУСК ───────────────────────────────────────────────────────────────────

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler)],
        states={
            GET_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            GET_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_message=False,
    )

    app.add_handler(CommandHandler("start", cmd_start := start))
    app.add_handler(conv_handler)
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown))

    logger.info("🤖 INEXMED Longevity Bot started!")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()

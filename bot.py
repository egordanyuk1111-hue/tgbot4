import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiohttp import web
# ==================== НАЛАШТУВАННЯ / НАСТРОЙКИ ====================
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 5151536500

CARD_REQUISITES = "💳 Карта: 5375 4115 9080 6894 (Monobank)"
CRYPTO_REQUISITES = (
    "🪙 CryptoBot / USDT (TRC-20): TTVSMVyKUyZCuEMpgZ5nCqjsNytvHFtyLx"
)

SERVICES = {
    "vizitka": {
        "price": 5,
        "name": {
            "ua": "Бот-візитка / Квіз",
            "ru": "Бот-визитка / Квиз",
            "en": "Business Card / Quiz Bot",
        },
    },
    "shop": {
        "price": 20,
        "name": {
            "ua": "Бот-магазин / Автопродажі",
            "ru": "Бот-магазин / Автопродажи",
            "en": "Shop Bot / Auto-sales",
        },
    },
    "custom": {
        "price": 50,
        "name": {
            "ua": "Складна система (CRM, Парсери)",
            "ru": "Сложная система (CRM, Парсеры)",
            "en": "Custom System (CRM, Parsers)",
        },
    },
}

MESSAGES = {
    "ua": {
        "welcome": (
            "👋 Ласкаво просимо до студії розробки Telegram-ботів!\nОберіть"
            " потрібний розділ у меню нижче:"
        ),
        "make_order": "🛒 Зробити замовлення",
        "our_works": "🤖 Наші роботи",
        "support": "💬 Підтримка",
        "change_lang": "🌐 Мова / Language",
        "select_service": "🛒 Оберіть тип бота та ознайомтеся з прайсом:",
        "back": "⬅️ Назад",
        "back_to_services": "⬅️ До вибору послуг",
        "restart": "✏️ Заповнити заново",
        "works_text": (
            "🤖 **Наші приклади робіт та портфоліо:**\n\n1. **Бот-візитка /"
            " Квіз:** @example_quiz_bot\n2. **Магазин автопродажів:**"
            " @example_shop_bot\n3. **Парсер & Крипто-бот:** @example_crypto_bot"
        ),
        "enter_tz": "Вы обрали: {name} (${price})\n\n📝 Коротко опишіть ТЗ:",
        "enter_contact": "📞 Вкажіть ваш контакт (номер або @username):",
        "form_title": "📋 ВАША АНКЕТА ЗАМОВЛЕННЯ:",
        "type": "• Тип",
        "tz": "• ТЗ",
        "contact": "• Контакт",
        "full_price": "💵 Повна вартість",
        "prepay": "📌 Передоплата (30%)",
        "pay_btn": "💳 Оплатити передоплату (${prepay})",
        "requisites_title": (
            "💳 РЕКВІЗИТИ ДЛЯ ОПЛАТИ (${prepay}):\n\n1. {crypto}\n\n2."
            " {card}\n\nПісля оплати натисніть кнопку нижче та надішліть чек:"
        ),
        "i_paid": "✅ Я оплатив (Надіслати чек)",
        "send_receipt": "📸 Надішліть скріншот чека про оплату:",
        "thanks": (
            "🎉 Дякуємо! Чек надіслано розробнику. Скоро зв'яжемося з вами!"
        ),
        "reset_text": (
            "🔄 Анкету скинуто.\n\n🛒 Оберіть тип бота та оформіть замовлення"
            " заново:"
        ),
    },
    "ru": {
        "welcome": (
            "👋 Добро пожаловать в студию разработки Telegram-ботов!\nВыберите"
            " нужный раздел в меню ниже:"
        ),
        "make_order": "🛒 Сделать заказ",
        "our_works": "🤖 Наши работы",
        "support": "💬 Поддержка",
        "change_lang": "🌐 Язык / Language",
        "select_service": "🛒 Выберите тип бота и ознакомьтесь с прайсом:",
        "back": "⬅️ Назад",
        "back_to_services": "⬅️ К выбору услуг",
        "restart": "✏️ Заполнить заново",
        "works_text": (
            "🤖 **Наши примеры работ и портфолио:**\n\n1. **Бот-визитка /"
            " Квіз:** @example_quiz_bot\n2. **Магазин автопродаж:**"
            " @example_shop_bot\n3. **Парсер & Крипто-бот:** @example_crypto_bot"
        ),
        "enter_tz": "Вы выбрали: {name} (${price})\n\n📝 Опишите кратко ТЗ:",
        "enter_contact": "📞 Укажите ваш контакт (номер или @username):",
        "form_title": "📋 ВАША АНКЕТА ЗАКАЗА:",
        "type": "• Тип",
        "tz": "• ТЗ",
        "contact": "• Контакт",
        "full_price": "💵 Полная стоимость",
        "prepay": "📌 Предоплата (30%)",
        "pay_btn": "💳 Оплатить предоплату (${prepay})",
        "requisites_title": (
            "💳 РЕКВИЗИТЫ ДЛЯ ОПЛАТЫ (${prepay}):\n\n1. {crypto}\n\n2."
            " {card}\n\nПосле оплаты нажмите кнопку ниже и отправьте чек:"
        ),
        "i_paid": "✅ Я оплатил (Отправить чек)",
        "send_receipt": "📸 Отправьте скриншот чека об оплате:",
        "thanks": (
            "🎉 Спасибо! Чек отправлен разработчику. Скоро свяжемся с вами!"
        ),
        "reset_text": (
            "🔄 Анкета сброшена.\n\n🛒 Выберите тип бота и оформите заказ"
            " заново:"
        ),
    },
    "en": {
        "welcome": (
            "👋 Welcome to the Telegram Bot Development Studio!\nSelect an"
            " option below:"
        ),
        "make_order": "🛒 Place an Order",
        "our_works": "🤖 Our Portfolio",
        "support": "💬 Support",
        "change_lang": "🌐 Language",
        "select_service": "🛒 Select bot type and check the price list:",
        "back": "⬅️ Back",
        "back_to_services": "⬅️ Back to services",
        "restart": "✏️ Start over",
        "works_text": (
            "🤖 **Our Portfolio:**\n\n1. **Quiz / Business Card Bot:**"
            " @example_quiz_bot\n2. **Shop / E-commerce Bot:**"
            " @example_shop_bot\n3. **Parser & Crypto Bot:**"
            " @example_crypto_bot"
        ),
        "enter_tz": (
            "Selected: {name} (${price})\n\n📝 Describe your task briefly:"
        ),
        "enter_contact": "📞 Provide your contact info (phone or @username):",
        "form_title": "📋 YOUR ORDER FORM:",
        "type": "• Type",
        "tz": "• Task",
        "contact": "• Contact",
        "full_price": "💵 Total Price",
        "prepay": "📌 Prepayment (30%)",
        "pay_btn": "💳 Pay prepayment (${prepay})",
        "requisites_title": (
            "💳 PAYMENT DETAILS (${prepay}):\n\n1. {crypto}\n\n2. {card}\n\nAfter"
            " payment, click below to upload receipt:"
        ),
        "i_paid": "✅ I have paid (Upload receipt)",
        "send_receipt": "📸 Send a screenshot of your receipt:",
        "thanks": (
            "🎉 Thank you! The receipt has been sent to the developer. We will"
            " contact you soon!"
        ),
        "reset_text": (
            "🔄 Form reset.\n\n🛒 Select bot type to place a new order:"
        ),
    },
}
# ====================================================

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


class OrderState(StatesGroup):
    task_description = State()
    contact = State()
    waiting_receipt = State()


def lang_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🇺🇦 Українська", callback_data="setlang_ua"
                ),
                InlineKeyboardButton(
                    text="🇷🇺 Русский", callback_data="setlang_ru"
                ),
                InlineKeyboardButton(
                    text="🇬🇧 English", callback_data="setlang_en"
                ),
            ]
        ]
    )


def main_keyboard(lang="ru"):
    m = MESSAGES.get(lang, MESSAGES["ru"])
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=m["make_order"], callback_data="make_order"
                )
            ],
            [
                InlineKeyboardButton(
                    text=m["our_works"], callback_data="our_works"
                )
            ],
            [
                InlineKeyboardButton(
                    text=m["support"], url="https://t.me/pomidor1087"
                )
            ],
            [
                InlineKeyboardButton(
                    text=m["change_lang"], callback_data="change_lang"
                )
            ],
        ]
    )


def services_keyboard(lang="ru"):
    m = MESSAGES.get(lang, MESSAGES["ru"])
    buttons = []
    for key, item in SERVICES.items():
        name = item["name"].get(lang, item["name"]["ru"])
        buttons.append(
            [
                InlineKeyboardButton(
                    text=f"{name} — ${item['price']}",
                    callback_data=f"select_{key}",
                )
            ]
        )
    buttons.append(
        [InlineKeyboardButton(text=m["back"], callback_data="to_main")]
    )
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@dp.message(Command("start"))
async def start_cmd(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "🌐 Choose your language / Оберіть мову / Выберите язык:",
        reply_markup=lang_keyboard(),
    )


@dp.callback_query(F.data == "change_lang")
async def change_lang_cmd(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "🌐 Choose language / Оберіть мову / Выберите язык:",
        reply_markup=lang_keyboard(),
    )


@dp.callback_query(F.data.startswith("setlang_"))
async def set_language(callback: types.CallbackQuery, state: FSMContext):
    lang = callback.data.split("_")[1]
    await state.update_data(user_lang=lang)
    m = MESSAGES[lang]
    await callback.message.edit_text(
        m["welcome"], reply_markup=main_keyboard(lang)
    )


@dp.callback_query(F.data == "to_main")
async def back_to_main(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("user_lang", "ru")
    await state.update_data(user_lang=lang)
    m = MESSAGES[lang]
    await callback.message.edit_text(
        m["welcome"], reply_markup=main_keyboard(lang)
    )


@dp.callback_query(F.data == "our_works")
async def show_works(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("user_lang", "ru")
    m = MESSAGES[lang]
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=m["back"], callback_data="to_main")]
        ]
    )
    await callback.message.edit_text(
        m["works_text"], reply_markup=kb, parse_mode="Markdown"
    )


@dp.callback_query(F.data == "make_order")
async def order_start(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("user_lang", "ru")
    m = MESSAGES[lang]
    await callback.message.edit_text(
        m["select_service"], reply_markup=services_keyboard(lang)
    )


@dp.callback_query(F.data.startswith("select_"))
async def service_selected(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("user_lang", "ru")
    m = MESSAGES[lang]

    service_key = callback.data.split("_")[1]
    service = SERVICES[service_key]
    s_name = service["name"].get(lang, service["name"]["ru"])

    await state.update_data(
        service_key=service_key, service_name=s_name, full_price=service["price"]
    )
    await state.set_state(OrderState.task_description)

    await callback.message.answer(
        m["enter_tz"].format(name=s_name, price=service["price"])
    )


@dp.message(OrderState.task_description)
async def process_task(message: types.Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("user_lang", "ru")
    m = MESSAGES[lang]

    await state.update_data(task=message.text)
    await state.set_state(OrderState.contact)
    await message.answer(m["enter_contact"])


@dp.message(OrderState.contact)
async def process_contact(message: types.Message, state: FSMContext):
    await state.update_data(contact=message.text)

    data = await state.get_data()
    lang = data.get("user_lang", "ru")
    m = MESSAGES[lang]

    full_price = data["full_price"]
    prepay_price = round(full_price * 0.3, 2)
    await state.update_data(prepay_price=prepay_price)

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=m["pay_btn"].format(prepay=prepay_price),
                    callback_data="pay_prepayment",
                )
            ],
            [
                InlineKeyboardButton(
                    text=m["restart"], callback_data="restart_order"
                )
            ],
            [
                InlineKeyboardButton(
                    text=m["back_to_services"], callback_data="make_order"
                )
            ],
        ]
    )

    await message.answer(
        f"{m['form_title']}\n\n"
        f"{m['type']}: {data['service_name']}\n"
        f"{m['tz']}: {data['task']}\n"
        f"{m['contact']}: {data['contact']}\n\n"
        f"{m['full_price']}: ${full_price}\n"
        f"{m['prepay']}: ${prepay_price}",
        reply_markup=kb,
    )


@dp.callback_query(F.data == "restart_order")
async def restart_order_process(
    callback: types.CallbackQuery, state: FSMContext
):
    data = await state.get_data()
    lang = data.get("user_lang", "ru")
    m = MESSAGES[lang]

    await state.clear()
    await state.update_data(user_lang=lang)
    await callback.message.edit_text(
        m["reset_text"], reply_markup=services_keyboard(lang)
    )


@dp.callback_query(F.data == "pay_prepayment")
async def send_payment_details(
    callback: types.CallbackQuery, state: FSMContext
):
    data = await state.get_data()
    lang = data.get("user_lang", "ru")
    m = MESSAGES[lang]
    prepay = data["prepay_price"]

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=m["i_paid"], callback_data="confirm_payment"
                )
            ]
        ]
    )

    await callback.message.answer(
        m["requisites_title"].format(
            prepay=prepay, crypto=CRYPTO_REQUISITES, card=CARD_REQUISITES
        ),
        reply_markup=kb,
    )


@dp.callback_query(F.data == "confirm_payment")
async def request_receipt(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("user_lang", "ru")
    m = MESSAGES[lang]

    await state.set_state(OrderState.waiting_receipt)
    await callback.message.answer(m["send_receipt"])


@dp.message(OrderState.waiting_receipt)
async def process_receipt(message: types.Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("user_lang", "ru")
    m = MESSAGES[lang]

    user = message.from_user
    username = f"@{user.username}" if user.username else "No username"

    admin_text = (
        f"🚨 **NEW ORDER / НОВЫЙ ЗАКАЗ!** 🚨\n\n"
        f"👤 Customer: {user.full_name} ({username})\n"
        f"ID: `{user.id}`\n"
        f"📞 Contact: `{data.get('contact')}`\n"
        f"⚙️ Type: {data.get('service_name')}\n"
        f"📝 Task: {data.get('task')}\n"
        f"💰 Prepayment: ${data.get('prepay_price')}\n"
        f"💵 Full price: ${data.get('full_price')}\n"
        f"🌐 Language: {lang.upper()}"
    )

    if message.photo:
        await bot.send_photo(
            ADMIN_ID,
            photo=message.photo[-1].file_id,
            caption=admin_text,
            parse_mode="Markdown",
        )
    else:
        await bot.send_message(
            ADMIN_ID,
            f"{admin_text}\n\n**Receipt text:**\n{message.text}",
            parse_mode="Markdown",
        )

    await message.answer(m["thanks"], reply_markup=main_keyboard(lang))
    await state.clear()
    await state.update_data(user_lang=lang)


async def main():
    # Запуск сервера для Render
    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", 10000)
    await site.start()

    # Твой обычный запуск бота
    await dp.start_polling(bot)
    
async def handle(request):
    return web.Response(text="Bot is running!")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())


import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile

# Данные из Secrets
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
MY_ID = os.environ.get("MY_TELEGRAM_ID")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ТВОЙ КОШЕЛЕК ИЗ СКРИНШОТА
USDT_ADDRESS = "TVUPaTscDo1QGMuKsTzHvedc9mwpMJLqrE"

# ТЕКСТ БЕСПЛАТНОГО ПЛАНА
FREE_PLAN_TEXT = (
    "🚀 <b>Welcome to your 7-Day Passion Reset (FREE)</b>\n\n"
    "<b>Day 1: Connection without Pressure.</b> 5 min of physical closeness tonight (hugging) with zero expectations.\n"
    "<b>Day 2: Digital Flirting.</b> Send one appreciative text message during the day.\n"
    "<b>Day 3: The 10-Minute Talk.</b> Share one thing you truly appreciate about your partner.\n"
    "<b>Day 4: Sensory Awakening.</b> Focus on touch — try a simple 5-minute neck massage.\n"
    "<b>Day 5: Eye Contact.</b> Spend 2 minutes looking into each other's eyes in silence.\n"
    "<b>Day 6: Nostalgia Trip.</b> Share your favorite memory from when you first met.\n"
    "<b>Day 7: The New Beginning.</b> Plan a 30-minute 'micro-date' with undivided attention.\n\n"
    "<i>Ready for the full transformation? Upgrade to the 30-day Manual below!</i>"
)

# КЛАВИАТУРЫ
def main_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔥 Start 7-Day Reset (FREE)", callback_data="start_reset")],
        [InlineKeyboardButton(text="📚 Get Full Passion Manual ($19)", callback_data="buy_guide")],
        [InlineKeyboardButton(text="💬 Get Personal Advice", callback_data="text_advice")]
    ])

def payment_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📸 I've sent the payment (Send Screenshot)", callback_data="send_proof")]
    ])

# КОМАНДЫ
@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Welcome! 👋\nReady to bring the spark back? Let's stop being roommates and start being lovers.",
        reply_markup=main_kb()
    )

# ОБРАБОТКА КНОПОК
@dp.callback_query(F.data == "start_reset")
async def handle_reset(callback: CallbackQuery):
    await callback.message.answer(FREE_PLAN_TEXT, parse_mode="HTML")
    await callback.answer()

@dp.callback_query(F.data == "buy_guide")
async def handle_buy(callback: CallbackQuery):
    await callback.message.answer(
        f"🚀 <b>To get the Full 30-Day Manual:</b>\n\n"
        f"1. Send <b>$19 USDT (TRC20)</b> to:\n<code>{USDT_ADDRESS}</code>\n\n"
        f"2. <b>After payment, click the button below and send me a screenshot of the receipt!</b>",
        parse_mode="HTML",
        reply_markup=payment_kb()
    )
    await callback.answer()

@dp.callback_query(F.data == "send_proof")
async def ask_proof(callback: CallbackQuery):
    await callback.message.answer("Please upload your payment screenshot (as a photo) now. 👇")
    await callback.answer()

@dp.callback_query(F.data == "text_advice")
async def handle_advice(callback: CallbackQuery):
    await callback.message.answer("I provide personal advice via messages. Leave your question here, and I'll get back to you! 👇")
    await callback.answer()

# ОБРАБОТКА СКРИНШОТОВ (Одобрение админом)
@dp.message(F.photo)
async def handle_screenshot(message: Message):
    if MY_ID:
        admin_kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Approve (Send PDF)", callback_data=f"approve_{message.from_user.id}")],
            [InlineKeyboardButton(text="❌ Decline", callback_data=f"decline_{message.from_user.id}")]
        ])

        await bot.send_photo(
            chat_id=MY_ID,
            photo=message.photo[-1].file_id,
            caption=f"💰 <b>New Payment!</b>\nFrom: {message.from_user.full_name}\nCheck wallet, then approve:",
            parse_mode="HTML",
            reply_markup=admin_kb
        )
        await message.answer("Thank you! I'm verifying your payment. You'll receive the manual as soon as it's confirmed. ⏳")

# ЛОГИКА ОДОБРЕНИЯ (ОТПРАВКА ФАЙЛА)
@dp.callback_query(F.data.startswith("approve_"))
async def approve_payment(callback: CallbackQuery):
    user_id = callback.data.split("_")[1]
    try:
        # Отправляем файл Manual.pdf
        guide_file = FSInputFile("Manual.pdf")
        await bot.send_document(
            chat_id=user_id,
            document=guide_file,
            caption="✅ <b>Payment confirmed!</b>\n\nYour Passion Manual is here. Start with Message #1 today! 🔥",
            parse_mode="HTML"
        )
        await callback.message.edit_caption(caption="✅ Approved! PDF sent to user.", parse_mode="HTML")
    except Exception as e:
        await callback.message.answer(f"Error: {e}. Check if Manual.pdf is in Replit.")
    await callback.answer()

@dp.callback_query(F.data.startswith("decline_"))
async def decline_payment(callback: CallbackQuery):
    user_id = callback.data.split("_")[1]
    await bot.send_message(user_id, "❌ Sorry, your payment could not be verified. Please contact support.")
    await callback.message.edit_caption(caption="❌ Declined. User notified.")
    await callback.answer()

# ОБРАБОТКА ТЕКСТОВЫХ СООБЩЕНИЙ
@dp.message()
async def collect_messages(message: Message):
    if message.text and not message.text.startswith('/'):
        await message.answer("✅ Got it! I'll get back to you shortly.")
        if MY_ID:
            await bot.send_message(chat_id=MY_ID, text=f"📩 <b>New Message:</b>\nFrom: {message.from_user.full_name}\nText: {message.text}", parse_mode="HTML")

async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    print("Bot is LIVE! Ready for sales.")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
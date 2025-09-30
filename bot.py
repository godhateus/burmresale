import os
from aiogram import Bot, Dispatcher, executor, types

# токен бота
TOKEN = os.getenv("BOT_TOKEN")  # удобно хранить в переменных окружения

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

# стартовое меню
@dp.message_handler(commands=['start'])
async def start_command(message: types.Message):
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    buttons = ["Рассчитать прибыль"]
    keyboard.add(*buttons)
    await message.answer("Привет! Я помогу рассчитать прибыль/убыток от перепродажи.\nНажми кнопку ниже 👇", reply_markup=keyboard)

# обработка кнопки
@dp.message_handler(lambda message: message.text == "Рассчитать прибыль")
async def ask_initial_price(message: types.Message):
    await message.answer("Введи *начальную цену* товара:", parse_mode="Markdown")
    # сохраняем шаг
    dp.current_state(user=message.from_user.id).set_state("awaiting_initial_price")

# сохраняем начальную цену
@dp.message_handler(state="awaiting_initial_price")
async def save_initial_price(message: types.Message):
    try:
        initial = float(message.text.replace(",", "."))
        dp.current_state(user=message.from_user.id).update_data(initial_price=initial)
        await message.answer("Теперь введи *цену продажи*:", parse_mode="Markdown")
        dp.current_state(user=message.from_user.id).set_state("awaiting_sale_price")
    except:
        await message.answer("Пожалуйста, введи число!")

# считаем формулу
@dp.message_handler(state="awaiting_sale_price")
async def calculate_profit(message: types.Message):
    try:
        sale = float(message.text.replace(",", "."))
        state = dp.current_state(user=message.from_user.id)
        data = await state.get_data()
        initial = data.get("initial_price")

        # формула
        initial_with_fee = initial * 1.02
        sale_after_fee = sale * 0.95 * 0.95
        profit = sale_after_fee - initial_with_fee

        # красиво выводим
        text = (
            f"🛒 Начальная цена: {initial:.2f}\n"
            f"➕ С комиссией (2%): {initial_with_fee:.2f}\n\n"
            f"💰 Цена продажи: {sale:.2f}\n"
            f"➖ После 1 комиссии -5%: {sale*0.95:.2f}\n"
            f"➖ После 2 комиссии -5%: {sale_after_fee:.2f}\n\n"
            f"📊 Итоговая прибыль: *{profit:.2f}*"
        )

        await message.answer(text, parse_mode="Markdown")
        await state.finish()

    except:
        await message.answer("Ошибка, введи число!")

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)

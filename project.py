import asyncio
import logging
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from aiogram.exceptions import TelegramAPIError

# 1. Токен бота
BOT_TOKEN = "8504076743:AAGOGDuW0MCnRTVqNBVbekJkt180YdXlOdM"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# --- КЛАВИАТУРЫ ---
# Вынесем создание стартовой клавиатуры в отдельную переменную,
# чтобы не дублировать код, так как она нам понадобится в двух местах.
def get_start_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Менің жобамды жіберу", callback_data="send_project")]
    ])


# 2. Обработчик команды /start
@dp.message(CommandStart())
async def command_start_handler(message: types.Message):
    await message.answer(
        "Қош келдіңіз 👋\nЖобаны алу үшін астындағы батырманы басыңыз.",
        reply_markup=get_start_keyboard()
    )


# 3. Обработчик нажатия на кнопку "Скинуть мой проект"
@dp.callback_query(F.data == "send_project")
async def send_project_handler(callback: types.CallbackQuery):
    file_path = "project.pdf"

    # НОВОЕ: Создаем клавиатуру с кнопкой "Назад"
    back_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Артқа", callback_data="back_to_start")]
    ])

    try:
        document = FSInputFile(file_path)

        # НОВОЕ: Добавляем клавиатуру back_keyboard к сообщению с файлом
        await callback.message.answer_document(
            document=document,
            caption="Менің жобам 🚀",
            reply_markup=back_keyboard
        )

        # Можно удалить предыдущее сообщение (где была кнопка "Скинуть мой проект"),
        # чтобы интерфейс был чище
        await callback.message.delete()

        await callback.answer()

    except FileNotFoundError:
        await callback.message.answer("Ой! Файл проекта не найден.")
        await callback.answer("Файл не найден!", show_alert=True)
    except TelegramAPIError as e:
        logging.error(f"Ошибка API: {e}")
        await callback.answer("Ошибка при отправке.", show_alert=True)


# 4. НОВОЕ: Обработчик нажатия на кнопку "Назад"
@dp.callback_query(F.data == "back_to_start")
async def back_to_start_handler(callback: types.CallbackQuery):
    # Удаляем сообщение с документом, под которым была нажата кнопка "Назад"
    await callback.message.delete()

    # Отправляем заново стартовое меню
    await callback.message.answer(
        "Қош келдіңіз 👋\nЖобаны алу үшін астындағы батырманы басыңыз.",
        reply_markup=get_start_keyboard()
    )

    # Завершаем обработку клика
    await callback.answer()


# 5. Главная функция
async def main():
    logging.basicConfig(level=logging.INFO)
    print("Бот іске қосылды!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
import os
import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

# Токен бота
TOKEN = "8610527645:AAHBlkuac9YB0Ui1b4JHZjXUESQssIbIsZ0"

# Папка с фотографиями
PHOTOS_FOLDER = "photos"

# Логирование (чтобы видеть ошибки)
logging.basicConfig(level=logging.INFO)


# Основная клавиатура
def main_keyboard():
    return ReplyKeyboardMarkup(
        [
            [KeyboardButton("Найти студента")],
            [KeyboardButton("/help")]
        ],
        resize_keyboard=True
    )


# Получаем фамилии из папки
def get_surnames():
    surnames = []

    # Если папки нет — создаём
    if not os.path.exists(PHOTOS_FOLDER):
        os.makedirs(PHOTOS_FOLDER)

    # Проходим по файлам
    for file in os.listdir(PHOTOS_FOLDER):
        name, ext = os.path.splitext(file)

        # Проверяем расширение
        if ext.lower() in [".jpg", ".png", ".jpeg"]:
            surnames.append(name)

    return surnames


# Клавиатура с фамилиями
def surname_keyboard():
    surnames = get_surnames()

    buttons = []
    row = []

    for i, surname in enumerate(surnames, 1):
        row.append(KeyboardButton(surname))

        # Делаем по 2 кнопки в ряд
        if i % 2 == 0:
            buttons.append(row)
            row = []

    # Если осталась одна кнопка
    if row:
        buttons.append(row)

    # Кнопка назад
    buttons.append([KeyboardButton("Назад")])

    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)


# Поиск фото
def find_photo(surname):
    surname = surname.strip().lower()

    for ext in [".jpg", ".png", ".jpeg"]:
        path = os.path.join(PHOTOS_FOLDER, surname + ext)
        if os.path.exists(path):
            return path

    return None


# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.effective_user.first_name

    await update.message.reply_text(
        f"Привет, {name}!\n\n"
        "Я могу найти фото студента.\n"
        "Выбери действие ниже.",
        reply_markup=main_keyboard()
    )


# /help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Помощь :(\n\n"
        "1. Нажми «Найти студента»\n"
        "2. Выбери фамилию из списка\n"
        "3. Получи фото\n",
        reply_markup=main_keyboard()
    )


# Обработка сообщений
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        text = update.message.text

        # Кнопка "Найти студента"
        if text == "Найти студента":
            await update.message.reply_text(
                "Выбери студента:",
                reply_markup=surname_keyboard()
            )
            return

        # Кнопка назад
        if text == "Назад":
            await update.message.reply_text(
                "Главное меню",
                reply_markup=main_keyboard()
            )
            return

        # Попытка найти фото по фамилии
        photo = find_photo(text)

        if photo:
            with open(photo, "rb") as img:
                await update.message.reply_photo(
                    photo=img,
                    caption=f"Фото студента: {text}"
                )
        else:
            await update.message.reply_text(
                "Фото не найдено",
                reply_markup=main_keyboard()
            )

    except Exception:
        await update.message.reply_text("Произошла ошибка")


# Запуск
def main():
    # Создаём папку если нет
    if not os.path.exists(PHOTOS_FOLDER):
        os.makedirs(PHOTOS_FOLDER)

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT, handle))

    print("Бот запущен")

    app.run_polling()


if __name__ == "__main__":
    main()

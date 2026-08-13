import os
import telebot
from telebot import types

TOKEN = os.getenv("TOKEN")

if not TOKEN:
    raise ValueError("TOKEN topilmadi!")

bot = telebot.TeleBot(TOKEN)

users = {}

questions = [
    {
        "question": "HTML nima uchun ishlatiladi?",
        "answers": [
            "Veb-sahifa yaratish",
            "Video montaj qilish",
            "Musiqa yozish",
            "Rasm chizish"
        ],
        "correct": 0
    },
    {
        "question": "CSS nima uchun ishlatiladi?",
        "answers": [
            "Veb-sahifani bezash",
            "Kompyuterni yoqish",
            "Video ko‘rish",
            "Fayl o‘chirish"
        ],
        "correct": 0
    },
    {
        "question": "Python nima?",
        "answers": [
            "Dasturlash tili",
            "Brauzer",
            "Telefon",
            "O‘yin"
        ],
        "correct": 0
    },
    {
        "question": "2 + 2 nechaga teng?",
        "answers": ["3", "4", "5", "6"],
        "correct": 1
    },
    {
        "question": "CSSda matnni tagiga chizish uchun nima ishlatiladi?",
        "answers": [
            "text-decoration",
            "font-size",
            "color",
            "background"
        ],
        "correct": 0
    }
]


@bot.message_handler(commands=["start"])
def start(message):
    users[message.chat.id] = {
        "question": 0,
        "score": 0
    }

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("🚀 Testni boshlash"))

    bot.send_message(
        message.chat.id,
        "🧠 BILIM TEST BOT\n\n"
        "5 ta savol.\n"
        "Har bir to‘g‘ri javob — 1 ball.\n\n"
        "Testni boshlash uchun tugmani bosing 👇",
        reply_markup=markup
    )


@bot.message_handler(
    func=lambda message: message.text == "🚀 Testni boshlash"
)
def start_test(message):
    users[message.chat.id] = {
        "question": 0,
        "score": 0
    }

    send_question(message.chat.id)


def send_question(chat_id):
    user = users[chat_id]
    number = user["question"]

    if number >= len(questions):
        finish_test(chat_id)
        return

    q = questions[number]

    markup = types.InlineKeyboardMarkup()

    for i, answer in enumerate(q["answers"]):
        markup.add(
            types.InlineKeyboardButton(
                f"{chr(65 + i)}) {answer}",
                callback_data=f"answer_{i}"
            )
        )

    bot.send_message(
        chat_id,
        f"❓ Savol {number + 1}/{len(questions)}\n\n"
        f"{q['question']}",
        reply_markup=markup
    )


@bot.callback_query_handler(
    func=lambda call: call.data.startswith("answer_")
)
def check_answer(call):
    chat_id = call.message.chat.id

    if chat_id not in users:
        bot.answer_callback_query(
            call.id,
            "Avval /start ni bosing!"
        )
        return

    user = users[chat_id]
    number = user["question"]

    if number >= len(questions):
        return

    selected = int(call.data.split("_")[1])
    correct = questions[number]["correct"]

    if selected == correct:
        user["score"] += 1
        result = "✅ To‘g‘ri!"
    else:
        correct_answer = questions[number]["answers"][correct]
        result = (
            f"❌ Noto‘g‘ri!\n"
            f"To‘g‘ri javob: {correct_answer}"
        )

    user["question"] += 1

    bot.answer_callback_query(call.id)
    bot.send_message(chat_id, result)

    send_question(chat_id)


def finish_test(chat_id):
    score = users[chat_id]["score"]

    if score == 5:
        message = "🏆 Ajoyib! Hammasi to‘g‘ri!"
    elif score >= 3:
        message = "👏 Yaxshi natija!"
    else:
        message = "💪 Yana mashq qilish kerak!"

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("🔄 Qayta test"))

    bot.send_message(
        chat_id,
        f"🎉 TEST TUGADI!\n\n"
        f"🏆 Natija: {score}/5\n\n"
        f"{message}",
        reply_markup=markup

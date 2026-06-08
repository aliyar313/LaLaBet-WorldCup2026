from database import get_open_matches, get_match, register_user, user_exists

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

INVITE_CODE = "CompeteForGlory"

waiting_for_code = {}
waiting_for_name = {}


def build_main_menu():
    keyboard = [
        [
            InlineKeyboardButton(
                "⚽ لیست بازی‌ها",
                callback_data="open_matches"
            )
        ],
        [
            InlineKeyboardButton(
                "📝 پیش‌بینی‌های من",
                callback_data="my_predictions"
            )
        ],
        [
            InlineKeyboardButton(
                "📊 جدول رده‌بندی",
                callback_data="leaderboard"
            )
        ],
        [
            InlineKeyboardButton(
                "📜 قوانین",
                callback_data="rules"
            )
        ]
    ]

    return InlineKeyboardMarkup(keyboard)


async def show_prediction_page(
    query,
    match_id,
    home_score,
    away_score
):

    match = get_match(match_id)

    if not match:
    
        await query.edit_message_text(
            "❌ بازی پیدا نشد."
        )

        return

    home_team = match[1]
    away_team = match[2]
    match_time = match[3]

    keyboard = [

    [
        InlineKeyboardButton(
            "➕",
            callback_data=f"hplus_{match_id}_{home_score}_{away_score}"
        ),
        InlineKeyboardButton(
            "➕",
            callback_data=f"aplus_{match_id}_{home_score}_{away_score}"
        )
    ],

    [
        InlineKeyboardButton(
            f"{home_team} [{home_score}]",
            callback_data="ignore"
        ),
        InlineKeyboardButton(
            f"[{away_score}] {away_team}",
            callback_data="ignore"
        )
    ],

    [
        InlineKeyboardButton(
            "➖",
            callback_data=f"hminus_{match_id}_{home_score}_{away_score}"
        ),
        InlineKeyboardButton(
            "➖",
            callback_data=f"aminus_{match_id}_{home_score}_{away_score}"
        )
    ],

    [
        InlineKeyboardButton(
            "✅ ثبت پیش‌بینی",
            callback_data=f"savepred_{match_id}_{home_score}_{away_score}"
        )
    ],

    [
        InlineKeyboardButton(
            "🔙 لیست بازی‌ها",
            callback_data="open_matches"
        )
    ]
]

    await query.edit_message_text(
    f"🏆 {home_team} vs {away_team}\n\n"
    f"🕒 {match_time}",
    reply_markup=InlineKeyboardMarkup(
        keyboard
    )
)


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    telegram_id = update.effective_user.id

    if user_exists(telegram_id):

        await update.message.reply_text(
            "🏆 LaLaBet World Cup 2026 🏆\n\n"
            "      Compete for Glory",
            reply_markup=build_main_menu()
        )

        return

    keyboard = [
        [
            InlineKeyboardButton(
                "🔑 ثبت نام",
                callback_data="register"
            )
        ]
    ]

    await update.message.reply_text(
        "🏆 LaLaBet World Cup 2026 🏆\n\n"
        "برای شرکت در مسابقه ابتدا ثبت نام کنید.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def text_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    telegram_id = update.effective_user.id

    text = update.message.text.strip()

    if telegram_id in waiting_for_code:

        if text.lower() != INVITE_CODE.lower():

            await update.message.reply_text(
                "❌ کد دعوت نامعتبر است."
            )

            return

        waiting_for_code.pop(
            telegram_id
        )

        waiting_for_name[
            telegram_id
        ] = True

        await update.message.reply_text(
            "✅ کد دعوت تایید شد.\n\n"
            "لطفاً نام و نام خانوادگی خود را به فارسی وارد کنید.\n\n"
            "این نام در جدول رده‌بندی مسابقات نمایش داده خواهد شد.\n\n"
            "مثال:\n"
            "علی احمدی"
        )

        return

    if telegram_id in waiting_for_name:

        full_name = text

        user = update.effective_user

        register_user(
            telegram_id=user.id,
            username=user.username,
            full_name=full_name
        )

        waiting_for_name.pop(
            telegram_id
        )

        await update.message.reply_text(
            f"✅ ثبت نام شما با موفقیت انجام شد.\n\n"
            f"نام نمایشی شما:\n"
            f"{full_name}",
            reply_markup=build_main_menu()
        )

        return


async def button_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    await query.answer()

    print("CALLBACK:", query.data)

    if query.data == "register":

        waiting_for_code[
            query.from_user.id
        ] = True

        await query.message.reply_text(
            "🔑 لطفاً کد دعوت را وارد کنید."
    )

        return

    if query.data == "open_matches":

        matches = get_open_matches()
        keyboard = []

        for match in matches:

            match_id = match[0]
            home_team = match[1]
            away_team = match[2]

            keyboard.append([
                InlineKeyboardButton(
                    f"{home_team} vs {away_team}",
                    callback_data=f"match_{match_id}"
                )
            ])

        keyboard.append([
            InlineKeyboardButton(
                "📋 همه بازی‌های باقی‌مانده",
                callback_data="all_matches"
            )
        ])

        keyboard.append([
            InlineKeyboardButton(
                "🔙 بازگشت",
                callback_data="main_menu"
            )
        ])

        
        await query.edit_message_text(
            "⚽ لیست بازی‌ها",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        return

    if query.data.startswith("match_"):

        match_id = int(query.data.split("_")[1])

        await show_prediction_page(
            query=query,
            match_id=match_id,
            home_score=0,
            away_score=0
        )

        return

    if query.data.startswith("hplus_"):

        _, match_id, home_score, away_score = query.data.split("_")

        await show_prediction_page(
            query=query,
            match_id=int(match_id),
            home_score=int(home_score) + 1,
            away_score=int(away_score)
        )

        return

    if query.data.startswith("aplus_"):

        _, match_id, home_score, away_score = query.data.split("_")

        await show_prediction_page(
            query=query,
            match_id=int(match_id),
            home_score=int(home_score),
            away_score=int(away_score) + 1
        )

        return

    if query.data.startswith("hminus_"):

        _, match_id, home_score, away_score = query.data.split("_")

        new_home_score = max(
            0,
            int(home_score) - 1
        )

        await show_prediction_page(
            query=query,
            match_id=int(match_id),
            home_score=new_home_score,
            away_score=int(away_score)
        )

        return

    if query.data.startswith("aminus_"):

        _, match_id, home_score, away_score = query.data.split("_")

        new_away_score = max(
            0,
            int(away_score) - 1
        )

        await show_prediction_page(
            query=query,
            match_id=int(match_id),
            home_score=int(home_score),
            away_score=new_away_score
        )

        return

    if query.data.startswith("savepred_"):
    
        _, match_id, home_score, away_score = query.data.split("_")

        match = get_match(int(match_id))

        home_team = match[1]
        away_team = match[2]

        await query.answer(
            "پیش‌بینی ثبت شد ✅",
            show_alert=True
        )

        await query.edit_message_text(
            f"✅ پیش‌بینی شما ثبت شد\n\n"
            f"🏆 {home_team} {home_score}-{away_score} {away_team}",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "⚽ لیست بازی‌ها",
                        callback_data="open_matches"
                    )
                ],
                [
                    InlineKeyboardButton(
                        "🏠 منوی اصلی",
                        callback_data="main_menu"
                    )
                ]
            ])
        )

        return

    if query.data == "all_matches":
    
        matches = get_open_matches(limit=500)

        keyboard = []

        for match in matches:

            match_id = match[0]
            home_team = match[1]
            away_team = match[2]

            keyboard.append([
                InlineKeyboardButton(
                    f"{home_team} vs {away_team}",
                    callback_data=f"match_{match_id}"
                )
            ])

        keyboard.append([
            InlineKeyboardButton(
                "🔙 لیست بازی‌ها",
                callback_data="open_matches"
            )
        ])

        await query.edit_message_text(
            "📋 همه بازی‌های باقی‌مانده",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        return

    if query.data == "rules":

        await query.edit_message_text(
            "📜 قوانین مسابقه\n\n"
            "🎯 نتیجه دقیق = 5 امتیاز\n"
            "🏆 برنده درست = 2 امتیاز\n"
            "🔒 پیش‌بینی‌ها تا شروع بازی مخفی هستند.",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "🔙 بازگشت",
                        callback_data="main_menu"
                    )
                ]
            ])
        )

        return

    if query.data == "main_menu":

        await query.edit_message_text(
            "🏆 LaLaBet World Cup 2026\n\n"
            "از منوی زیر انتخاب کنید:",
            reply_markup=build_main_menu()
        )

        return

    if query.data == "ignore":

        await query.answer()
        return

    await query.answer(
        "این بخش هنوز ساخته نشده",
        show_alert=True
    )
app = Application.builder().token(
    BOT_TOKEN
).build()

app.add_handler(
    CommandHandler("start", start)
)

app.add_handler(
    CallbackQueryHandler(button_handler)
)

app.add_handler(
    MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        text_handler
    )
)


async def error_handler(update, context):
    print("ERROR:")
    print(context.error)
app.add_error_handler(error_handler)

print("Bot is running...")

app.run_polling()

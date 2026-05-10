import os
import json
import asyncio
import logging
import datetime

from groq import Groq
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
GROQ_API_KEY = os.environ["GROQ_API_KEY"]
CHAT_ID = int(os.environ["CHAT_ID"])
HEURE_ENVOI = int(os.environ.get("HEURE_ENVOI", "8"))

logging.basicConfig(level=logging.INFO)
client = Groq(api_key=GROQ_API_KEY)
sessions = {}


def generer_questions():
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1500,
        messages=[
            {
                "role": "system",
                "content": """Tu es un prof de maths pour la classe de Première STI2D/SIN.
Génère exactement 6 questions QCM de maths niveau bac, variées.
Thèmes : suites, dérivées, second degré, probabilités, trigonométrie, vecteurs.
Réponds UNIQUEMENT avec un JSON valide, sans texte avant ou après, sans backticks.
Format :
{"questions":[{"question":"énoncé","options":["A. texte","B. texte","C. texte","D. texte"],"answer":0,"explanation":"explication simple 2-3 phrases"}]}
answer est l index (0 à 3)."""
            },
            {
                "role": "user",
                "content": "Génère 6 QCM de maths pour le bac de première."
            }
        ]
    )
    texte = response.choices[0].message.content.strip()
    data = json.loads(texte)
    return data["questions"]


async def envoyer_question(bot, chat_id):
    state = sessions[chat_id]
    idx = state["current"]
    q = state["questions"][idx]
    lettres = ["A", "B", "C", "D"]

    texte = f"*Question {idx + 1} / 6*\n\n{q['question']}\n\n"
    for i, opt in enumerate(q["options"]):
        label = opt
        for prefix in ["A. ", "B. ", "C. ", "D. "]:
            label = label.replace(prefix, "")
        texte += f"*{lettres[i]}.* {label}\n"

    clavier = InlineKeyboardMarkup([[
        InlineKeyboardButton(l, callback_data=str(i))
        for i, l in enumerate(lettres)
    ]])
    await bot.send_message(chat_id, texte, parse_mode="Markdown", reply_markup=clavier)


async def demarrer_quiz(bot, chat_id):
    await bot.send_message(chat_id, "🎯 *QCM de Maths — Bac Première*\n\n⏳ Je génère tes 6 questions...", parse_mode="Markdown")
    try:
        questions = generer_questions()
    except Exception as e:
        await bot.send_message(chat_id, f"❌ Erreur : {e}\nRéessaie avec /quiz")
        return
    sessions[chat_id] = {"questions": questions, "current": 0, "answers": [], "score": 0}
    await envoyer_question(bot, chat_id)


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Salut ! Tape /quiz ou envoie *go* pour commencer tes questions du jour 🎯", parse_mode="Markdown")


async def cmd_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await demarrer_quiz(context.bot, update.effective_chat.id)


async def cmd_go(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await demarrer_quiz(context.bot, update.effective_chat.id)


async def handle_reponse(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    chat_id = query.message.chat_id

    if chat_id not in sessions:
        await query.message.reply_text("Tape /quiz pour démarrer !")
        return

    state = sessions[chat_id]
    idx = state["current"]
    q = state["questions"][idx]
    reponse_user = int(query.data)
    bonne_reponse = q["answer"]
    lettres = ["A", "B", "C", "D"]

    state["answers"].append(reponse_user)
    if reponse_user == bonne_reponse:
        state["score"] += 1
        resultat = "✅ *Bonne réponse !*"
    else:
        resultat = f"❌ *Mauvaise réponse.* La bonne était *{lettres[bonne_reponse]}*."

    await query.edit_message_reply_markup(reply_markup=None)
    await context.bot.send_message(chat_id, f"{resultat}\n\n💡 {q['explanation']}", parse_mode="Markdown")

    state["current"] += 1
    if state["current"] < 6:
        await asyncio.sleep(1)
        await envoyer_question(context.bot, chat_id)
    else:
        score = state["score"]
        commentaires = ["C'est dur pour l'instant 💪", "Continue 💪", "Pas mal 📚", "Bien joué 👍", "Très bien 🌟", "Excellent 🔥", "Parfait 🏆"]
        await context.bot.send_message(chat_id, f"*Score : {score} / 6*\n\n{commentaires[score]}\n\nTape /quiz ou *go* pour recommencer !", parse_mode="Markdown")
        del sessions[chat_id]


async def quiz_auto(context: ContextTypes.DEFAULT_TYPE):
    await demarrer_quiz(context.bot, CHAT_ID)


def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("quiz", cmd_quiz))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex(r'(?i)^go$'), cmd_go))
    app.add_handler(CallbackQueryHandler(handle_reponse))

    app.job_queue.run_daily(
        quiz_auto,
        time=datetime.time(hour=HEURE_ENVOI, minute=0),
    )

    print(f"✅ Bot démarré — quiz automatique à {HEURE_ENVOI}h00")
    app.run_polling()


if __name__ == "__main__":
    main()

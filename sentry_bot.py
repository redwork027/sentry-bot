import logging
import pandas as pd
from datetime import datetime, timedelta

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
)

# 🔑 PUT YOUR BOT TOKEN HERE
TOKEN = "8704491412:AAF0BXpSYYM78RPf4stHOjA7NEDjqoLNsgc"

# Logging
logging.basicConfig(level=logging.INFO)

# File for incidents
INCIDENT_FILE = "incidents.csv"

# Create file if it doesn't exist
try:
    pd.read_csv(INCIDENT_FILE)
except:
    df = pd.DataFrame(columns=["Time", "Details"])
    df.to_csv(INCIDENT_FILE, index=False)

# 🛡️ START COMMAND
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🛡️ Sentry online.\nCommands:\n/log\n/startshift\n/endshift\n/remind")

# 📝 LOG INCIDENT
async def log_incident(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = " ".join(context.args)
    time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    df = pd.read_csv(INCIDENT_FILE)
    new_entry = pd.DataFrame([[time, text]], columns=["Time", "Details"])
    df = pd.concat([df, new_entry], ignore_index=True)
    df.to_csv(INCIDENT_FILE, index=False)

    await update.message.reply_text(f"✅ Incident logged:\n{text}")

# ⏱️ START SHIFT
async def start_shift(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["shift_start"] = datetime.now()
    await update.message.reply_text(f"🟢 Shift started: {datetime.now().strftime('%H:%M')}")

# ⏱️ END SHIFT
async def end_shift(update: Update, context: ContextTypes.DEFAULT_TYPE):
    start = context.user_data.get("shift_start")

    if not start:
        await update.message.reply_text("❌ No active shift.")
        return

    duration = datetime.now() - start
    await update.message.reply_text(f"🔴 Shift ended.\nDuration: {str(duration).split('.')[0]}")

# 🔔 REMINDER FUNCTION
async def reminder_callback(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    await context.bot.send_message(job.chat_id, text=f"🔔 Reminder: {job.data}")

# 🔔 CUSTOM REMIND COMMAND
async def remind(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        minutes = int(context.args[0])
        message = " ".join(context.args[1:])

        if not message:
            await update.message.reply_text("❌ Add a reminder message.")
            return

        context.job_queue.run_once(
            reminder_callback,
            when=timedelta(minutes=minutes),
            chat_id=update.effective_chat.id,
            data=message,
        )

        await update.message.reply_text(f"⏱️ Reminder set for {minutes} minutes:\n{message}")

    except:
        await update.message.reply_text("❌ Usage: /remind 10 Check toilets")

# 🚀 MAIN
if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("log", log_incident))
    app.add_handler(CommandHandler("startshift", start_shift))
    app.add_handler(CommandHandler("endshift", end_shift))
    app.add_handler(CommandHandler("remind", remind))

    print("🛡️ Sentry running (custom reminder mode)...")
    app.run_polling()
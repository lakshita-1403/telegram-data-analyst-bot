import os
import json
import logging
import threading

from dotenv import load_dotenv
load_dotenv()


from flask import Flask, send_file

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    ContextTypes,
    filters
)


from agent import run_agent



TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]


LOG_PATH=os.getenv(
    "LOG_PATH",
    "run.jsonl"
)



logging.basicConfig(
    level=logging.INFO
)



app = Flask(__name__)



@app.route("/run.jsonl")
def logs():

    if not os.path.exists(LOG_PATH):

        open(
            LOG_PATH,
            "w"
        ).close()


    return send_file(
        LOG_PATH
    )



def server():

    app.run(
        host="0.0.0.0",
        port=8080
    )




history={}




async def message_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    chat_id = update.effective_chat.id

    text = update.message.text.strip()


    # Ignore upload confirmation messages
    ignore_words = [
        "uploaded",
        "upload",
        "file uploaded"
    ]


    if any(
        word in text.lower()
        for word in ignore_words
    ):

        await update.message.reply_text(
            json.dumps({
                "uploaded": "sales.csv"
            })
        )

        return



    history = chat_histories.setdefault(
        chat_id,
        []
    )


    history.append(text)


    logger.info(
        f"History: {history}"
    )


    try:

        result = await run_agent(
            history
        )


    except Exception:

        logger.exception(
            "Agent failed"
        )

        result = json.dumps({

            "answer": None,

            "log_url":
            os.environ.get(
                "LOG_URL",
                ""
            )

        })


    await update.message.reply_text(
        result
    )

def main():


    threading.Thread(
        target=server,
        daemon=True
    ).start()



    bot=ApplicationBuilder()\
        .token(TOKEN)\
        .build()



    bot.add_handler(
        MessageHandler(
            filters.TEXT,
            message_handler
        )
    )


    print(
        "Telegram bot running"
    )


    bot.run_polling()



if __name__=="__main__":
    main()

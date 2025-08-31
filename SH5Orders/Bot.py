import asyncio
import logging
import os
import json
import datetime
from logging.handlers import TimedRotatingFileHandler
import configparser

from sqlalchemy.orm import Session
from telegram.ext import (
    Application,
    MessageHandler,
    filters
)
from sqlalchemy import create_engine
from SettingsModels import *

CONFIG_FILE = 'Config.ini'


# async def get_reports():
#     try:
#         odocs = sh_api.ODocs(date=datetime.datetime.today().date())
#         logger.debug(json.dumps(odocs, indent=4, ensure_ascii=False))
#         for doc in odocs:
#             doc = sh_api.ODoc(rid=doc['rid'], guid=doc['guid'])
#             logger.debug(json.dumps(doc, indent=4, ensure_ascii=False))
#         msg = f"{json.dumps(doc, indent=4, ensure_ascii=False)}"
#         await application.bot.send_message(
#             config.get('Bot', 'chat'),
#             text=f"<code>{msg}</code>",
#             parse_mode='HTML'
#         )
#     except Exception as e:
#         logger.error('getting docs failed: ' + str(e))


async def get_message(update, context):
    """Echo the user message."""
    try:
        if update.channel_post is not None:
            if update.channel_post.chat.type == 'channel':
                logger.debug(update.channel_post)
                # await update.channel_post.reply_text(f'Айди вашего канала:{update.channel_post.chat.id}')
                with Session(settings_engine) as session:
                    channel = session.query(TG_CHANNELS).filter(
                        TG_CHANNELS.channel_id == update.channel_post.chat.id).first()
                    if channel is None:
                        session.add(
                            TG_CHANNELS(
                                channel_id=update.channel_post.chat.id,
                                channel_name=update.channel_post.chat.title,
                                channel_type=update.channel_post.chat.type
                            )
                        )
                        session.commit()
    except Exception as e:
        logger.error(str(e))
    try:
        if update.message is not None:
            if update.message.chat.type == 'supergroup' or update.message.chat.type == 'group':
                logger.debug(update.message)
                with Session(settings_engine) as session:
                    channel = session.query(TG_CHANNELS).filter(
                        TG_CHANNELS.channel_id == update.message.chat.id).first()
                    if channel is None:
                        session.add(
                            TG_CHANNELS(
                                channel_id=update.message.chat.id,
                                channel_name=update.message.chat.title,
                                channel_type=update.message.chat.type
                            )
                        )
                        session.commit()
                # await update.message.reply_text(f'Айди вашей группы:{update.message.chat.id}')
            elif update.message.chat.type == 'private':
                logger.debug(update.message)
                # await update.message.reply_text(f'Ваш телеграмм айди:{update.message.chat.id}')
            else:
                logger.debug(update.message)
                # await update.message.reply_text(f'Тип вашего сообщения: {update.message.chat.type}. Мы не знаем ваш айди')
    except Exception as e:
        logger.error(str(e))


if __name__ == '__main__':
    config = configparser.ConfigParser()
    config.read(CONFIG_FILE)

    """ Initialize logging """
    logger = logging.getLogger("Rotating Log")
    if not os.path.exists(config['Log']['log_dir']):
        os.makedirs(config['Log']['log_dir'])
    logger.setLevel(config.getint('Log', 'log_level'))
    handler = TimedRotatingFileHandler(config['Log']['log_dir'] + "/Bot.log",
                                       when="d",
                                       interval=config.getint('Log', 'log_interval'),
                                       backupCount=config.getint('Log', 'log_count'))
    handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(handler)

    logger.info('Start script...')

    try:
        if config['Settings_DB']['type'] == 'sqlite':
            settings_engine = create_engine(f"sqlite:///{config['Settings_DB']['name']}",
                                            echo=False,
                                            connect_args={"check_same_thread": False})
        elif config['Settings_DB']['type'] == 'postgresql':
            settings_engine = create_engine(
                f"postgresql+psycopg2://{config['Settings_DB']['user']}:{config['Settings_DB']['password']}@{config['Settings_DB']['server']}:{config['Settings_DB']['port']}/{config['Settings_DB']['name']}",
                echo=False
            )
        else:
            raise Exception(f"Settings DB type {config['Settings_DB']['type']} not supported")
    except Exception as e:
        logger.error(str(e))
        exit(1)

    try:
        """Run the bot."""
        # Create the Application and pass it your bot's token.
        application = Application.builder().token(config.get('Bot', 'token')).build()
        # on non command i.e message - echo the message on Telegram
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, get_message))
        # Run the bot until the user presses Ctrl-C
        if config.getboolean('Bot', 'get_updates'):
            if 'webhook_url' in config['Bot']:
                logger.info(
                    f"WebHook starting on: {config.get('Bot', 'webhook_url')}/{config['Bot']['token']}")
                application.run_webhook(
                    listen='0.0.0.0',
                    port=config.getint('Bot', 'port'),
                    secret_token=config.get('Bot', 'secret_token'),
                    webhook_url=config.get('Bot', 'webhook_url')
                )
            else:
                application.run_polling()
                logger.info('Start polling updates')

    except Exception as e:
        logger.error(str(e))
        exit(1)

    # loop = asyncio.new_event_loop()
    # asyncio.set_event_loop(loop)

    # try:
    #     logger.debug(f"Starting timer with {config.getint('Timer', 'interval')} sec interval")
    #     rt = RepeatedTimer(config.getint('Timer', 'interval'),
    #                        get_reports,
    #                        loop=loop)  # it auto-starts, no need of rt.start()
    # except Exception as e:
    #     logger.error(f'Error starting timer: {str(e)}')
    #
    # loop.run_until_complete(get_reports())
    # loop.run_forever()

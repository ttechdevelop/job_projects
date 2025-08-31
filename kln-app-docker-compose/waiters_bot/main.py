import os
import mysql
import logging
import traceback
import configparser
from logging.handlers import TimedRotatingFileHandler

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, MessageHandler, CallbackQueryHandler,
    ContextTypes, CommandHandler, filters
)

CONFIG_FILE = '../config.ini'


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error(str(context.error))
    tb_list = traceback.format_exception(None, context.error, context.error.__traceback__)
    tb = ''.join(tb_list)
    logger.debug(tb)


async def get_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.debug(str(update.message.chat))
    logger.debug(f"{update.message.from_user.first_name} {update.message.from_user.last_name} {update.message.from_user.id} : {update.message.text}") #!!!

    if update.message.chat.type == 'private':
        try:
            await context.bot.delete_message(chat_id=update.message.chat.id, message_id=update.message.message_id)
        except Exception as e:
            logger.error(str(e))

        try:
            user = Db.get_user(update.message.from_user.id)
            logger.debug(f'User: {user.name}, Role: {user.role}')
        except Exception as e:
            logger.error(str(e))
            try:
                await update.message.reply_text(f'Вы не авторизованы, ваш айди {update.message.from_user.id}')
            except Exception as e:
                logger.error(str(e))
            return

        if user.role in ['2', '3']:
            try:
                rests = Db.get_user_restaurants(user)
                keyboard = [[InlineKeyboardButton(r.name, callback_data=f'rest {r.id}')] for r in rests]
                reply_markup = InlineKeyboardMarkup(keyboard)
                await context.bot.send_message(chat_id=update.message.chat.id,
                                               text='Выберите объект',
                                               reply_markup=reply_markup, parse_mode='HTML')
            except Exception as e:
                logger.error(str(e))
                await update.message.reply_text('Нет доступных ресторанов')
        else:
            await update.message.reply_text('Вы не обладаете необходимыми правами для выполнения операции')


async def get_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    try:
        await context.bot.delete_message(chat_id=query.message.chat.id, message_id=query.message.message_id)
    except Exception as e:
        logger.error(str(e))

    data = query.data.split()

    if 'quest' in data:
        try:
            rest = int(data[1])     # ресторан
            user = int(data[3])     # официант
            list_id = int(data[5])  # чеклист
            quest = int(data[7])    # вопрос
            mark = int(data[9])     # оценка
            attempt = int(data[11]) # попытка

            try:
                manager = Db.get_user(query.from_user.id)
                Db.add_result(manager_id=manager.id, user_id=user, rest_id=rest, list_id=list_id,
                              question_id=quest, mark=mark, attempt=attempt)
            except Exception as e:
                logger.error(str(e))
                await query.message.reply_text(f'Вы не авторизованы, ваш айди {query.from_user.id}')
        except Exception as e:
            logger.error(str(e))

    elif 'list' in data:
        try:
            rest = int(data[1])
            user = int(data[3])
            list_id = int(data[5])
            questions = Db.get_questions(list_id)
            waiter = Db.get_waiter(user)
            attempt = Db.new_attempt()
            for q in questions:
                keyboard = [[
                    InlineKeyboardButton('Да', callback_data=f'rest {rest} user {user} list {list_id} quest {q.id} mark 1 att {attempt}'),
                    InlineKeyboardButton('Нет', callback_data=f'rest {rest} user {user} list {list_id} quest {q.id} mark 0 att {attempt}')
                ]]
                reply_markup = InlineKeyboardMarkup(keyboard)
                await context.bot.send_message(chat_id=query.message.chat.id,
                                               text=f'<b>{waiter.russian_name}</b>\n{q.text}',
                                               reply_markup=reply_markup, parse_mode='HTML')
        except Exception as e:
            logger.error(str(e))

    elif 'user' in data:
        try:
            rest = int(data[1])
            user = int(data[3])
            checklists = Db.get_checklists()
            keyboard = [[InlineKeyboardButton(c.checklist_name, callback_data=f'rest {rest} user {user} list {c.id}')] for c in checklists]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await context.bot.send_message(chat_id=query.message.chat.id,
                                           text='Выберите опросник',
                                           reply_markup=reply_markup, parse_mode='HTML')
        except Exception as e:
            logger.error(str(e))

    elif 'rest' in data:
        try:
            rest = int(data[1])
            users = Db.get_waiters(mysql.Restaurant(id=rest))
            keyboard = [[InlineKeyboardButton(u.russian_name, callback_data=f'rest {rest} user {u.id}')] for u in users]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await context.bot.send_message(chat_id=query.message.chat.id,
                                           text='Выберите официанта',
                                           reply_markup=reply_markup, parse_mode='HTML')
        except Exception as e:
            logger.error(str(e))


def setup_logger(config):
    log_dir = config['Log']['log_dir']
    os.makedirs(log_dir, exist_ok=True)

    log = logging.getLogger("Rotating Log")
    log.setLevel(config.getint('Log', 'log_level'))
    handler = TimedRotatingFileHandler(
        os.path.join(log_dir, "KLN.log"),
        when="d",
        interval=config.getint('Log', 'log_interval'),
        backupCount=config.getint('Log', 'log_count')
    )
    handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    log.addHandler(handler)
    return log


def main():
    global Db, logger
    print("Запуск бота...")

    config = configparser.ConfigParser()
    config.read(CONFIG_FILE)

    logger = setup_logger(config)
    logger.info('Start KLN Bot script...')

    Db = mysql.DB()

    application = ApplicationBuilder().token(config['Bot']['token']).build()
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, get_message))
    application.add_handler(CallbackQueryHandler(get_callback))
    application.add_error_handler(error_handler)

    webhook_host = config['Webhook']['host']
    webhook_port = int(config['Webhook']['port'])

    logger.info(f'Starting bot webhook at {webhook_host}...')
    print(f"Бот успешно запущен и слушает на webhook: {webhook_host}")

    application.run_webhook(
        listen="0.0.0.0",
        port=webhook_port,
        webhook_url=webhook_host,
        allowed_updates=Update.ALL_TYPES
    )


if __name__ == '__main__':
    main()
    
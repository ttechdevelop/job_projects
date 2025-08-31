from flask import Flask
from flask_login import LoginManager, UserMixin
from sqlalchemy import create_engine
import os
import asyncio
import configparser
import logging
from logging.handlers import TimedRotatingFileHandler

from SH5api import SH5api
from SettingsModels import USERS

from telegram.ext import (Application)

""" Get config """
config = configparser.ConfigParser(
    converters={'list': lambda x: [i.strip() for i in x.split(',')]}
)  # создаём объекта парсера
config.read('Config.ini', encoding='utf-8')  # читаем конфиг

""" Initialize logging """
logger = logging.getLogger("Rotating Log")
logger.setLevel(config.getint('Log', 'log_level'))
if not os.path.exists(config['Log']['log_dir']):
    os.makedirs(config['Log']['log_dir'])
handler = TimedRotatingFileHandler(config['Log']['log_dir'] + "/app.log",
                                   when="d",
                                   interval=config.getint('Log', 'log_interval'),
                                   backupCount=config.getint('Log', 'log_count'))
handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
logger.addHandler(handler)
logging.root.handlers = [handler]

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret'
app.config['ALLOWED_EXTENSIONS'] = {'xlsx', 'xls', 'csv'}
app.config['UPLOAD_FOLDER'] = 'upload'
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])
if config['Log']['log_Level'] == '10':
    app.config['DEBUG'] = True

logger = app.logger

sh_api = SH5api(
    server=config['SH5']['server'],
    port=config['SH5']['port'],
    user=config['SH5']['user'],
    password=config['SH5']['password']
)

try:
    if config['API_DB']['type'] == 'sqlite':
        sh5_engine = create_engine(f"sqlite:///{config['API_DB']['name']}",
                                   echo=False,
                                   connect_args={"check_same_thread": False})
    elif config['API_DB']['type'] == 'postgresql':
        sh5_engine = (create_engine
            (
            f"postgresql+psycopg2://{config['API_DB']['user']}:{config['API_DB']['password']}@{config['API_DB']['server']}:{config['API_DB']['port']}/{config['API_DB']['name']}",
            echo=False
        ))
    else:
        raise Exception(f"API DB type {config['API_DB']['type']} not supported")
except Exception as e:
    logger.error(str(e))
    exit(1)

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

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login_page'

session_users = []

try:
    """Initialize telegram-bot."""
    # Create the Application and pass it your bot's token.
    telegram_app = Application.builder().token(config.get('Bot', 'token')).build()
except Exception as e:
    logger.error(str(e))

logger.info('Start..')


class User(UserMixin, USERS):
    __tablename__ = 'users'

    def is_active(self):
        """True, as all users are active."""
        return True

    def get_id(self):
        """Return the id to satisfy Flask-Login's requirements."""
        return self.id

    def is_authenticated(self):
        """Return True if the user is authenticated."""
        return True

    def is_anonymous(self):
        """False, as anonymous users aren't supported."""
        return False


@login_manager.user_loader
def user_loader(user_id):
    """Given *user_id*, return the associated User object.
    :param unicode user_id: user_id user to retrieve
    """
    for u in session_users:
        if u.id == user_id:
            return u
    return None

import configparser
import logging
from logging.handlers import TimedRotatingFileHandler
import os
from flask import Flask, session, redirect, url_for, request, render_template
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from flask_babelex import Babel
from flask_admin import Admin, BaseView, expose, AdminIndexView
from flask_admin.contrib.sqla import ModelView
from models import Base, Guests, Checks, Dishes, Coupons 
from flask_cors import CORS

# --- ЛОГИКА АДМИНКИ ---
class AuthMixin:
    """Проверяет, залогинен ли админ."""
    def is_accessible(self):
        return session.get('admin_logged_in')

    def _handle_view(self, name, **kwargs):
        if not self.is_accessible():
            return redirect(url_for('admin_login', next=request.url))

class AdminModelView(AuthMixin, ModelView):
    pass

class MyAdminIndexView(AuthMixin, AdminIndexView):
    pass

# --- КЛАСС ДЛЯ УПРАВЛЕНИЯ ЧЕКАМИ ---
class CheckAdminView(AuthMixin, ModelView):
    # Показываем пользователя в списке
    column_list = ['id', 'guest', 'number', 'date', 'sum']
    
    # Добавляем фильтр по пользователю (по полю 'guest')
    column_filters = ['guest']
    
    # Добавляем поиск по имени и телефону пользователя
    column_searchable_list = ['guest.name', 'guest.tel', 'number']
    
    # Сортируем по дате по умолчанию (новые сверху)
    column_default_sort = ('date', True)

class LogoutView(BaseView):
    @expose('/')
    def index(self):
        session.pop('admin_logged_in', None)
        return redirect(url_for('admin.index'))
    
    def is_accessible(self):
        return session.get('admin_logged_in')
    
# --- КЛАСС ДЛЯ УПРАВЛЕНИЯ КУПОНАМИ ---
class CouponAdminView(AuthMixin, ModelView):
    # Указываем, какие колонки будут видны в списке
    column_list = ['id', 'guest', 'status', 'date_released', 'expiration_date']
    
    # Делаем поле 'status' редактируемым прямо в списке
    column_editable_list = ['status']

    # Указываем, какие колонки будут участвовать в поиске
    column_searchable_list = ['guest.name', 'guest.tel']

    # Убедимся, что 'status' есть в форме редактирования
    form_columns = ['guest', 'status', 'date_released', 'expiration_date', 'date_used']

    # Указываем, какие варианты доступны для поля 'status'
    form_choices = {
        'status': [
            ('available', 'Активен'),
            ('used', 'Использован'),
            ('inactive', 'Неактивен')
        ]
    }
    
    # Убедимся, что 'status' есть в форме редактирования
    form_columns = ['guest', 'status', 'date_released', 'expiration_date', 'date_used']

    # Чтобы в выпадающем списке отображались имена и телефоны, а не 'Guests object'
    form_ajax_refs = {
        'guest': {
            'fields': ('name', 'tel'),
            'placeholder': 'Пожалуйста, выберите гостя',
            'page_size': 10
        }
    }



class DishAdminView(AuthMixin, ModelView):
    # Показываем нужные поля
    column_list = ['name', 'code', 'is_lunch']
    
    # Добавляем фильтр по флагу 'is_lunch'
    column_filters = ['is_lunch']
    
    # Делаем флаг 'is_lunch' редактируемым прямо в списке
    column_editable_list = ['is_lunch']
    
    # Поиск по названию и коду
    column_searchable_list = ['name', 'code']


# --- ФАБРИКА ПРИЛОЖЕНИЯ ---
def create_app():
    app = Flask(__name__)
    
    CORS(app, 
         resources={r"/api/*": {"origins": "*"}}, 
         automatic_options=True
    )


    # --- Загрузка конфигурации ---
    config = configparser.ConfigParser()
    config.read('config.ini', encoding='utf-8')
    
    app.config['APP_CONFIG'] = config # Сохраняем весь конфиг
    app.config['SECRET_KEY'] = 'a_very_secret_key_for_sessions_to_avoid_errors'
    app.config['PORT'] = int(config.get('HTTP', 'port', fallback=5000))

    # --- НОВЫЙ БЛОК НАСТРОЙКИ ЯЗЫКА ---
    app.config['BABEL_DEFAULT_LOCALE'] = 'ru' # Устанавливаем русский язык по умолчанию
    babel = Babel(app)

    # --- БЛОК НАСТРОЙКИ ЛОГГЕРА ---
    log_dir = config.get('Log', 'log_dir', fallback='log')
    log_level = config.getint('Log', 'log_level', fallback=logging.INFO) # 20 = INFO
    log_count = config.getint('Log', 'log_count', fallback=10)
    
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    # Создаем наш собственный логгер
    logger = logging.getLogger("freelunch_logger")
    logger.setLevel(log_level) 
    if not logger.handlers:
        log_file_path = os.path.join(log_dir, "app.log")
        handler = TimedRotatingFileHandler(
            log_file_path, 
            when="d", 
            interval=1, 
            backupCount=log_count,
            encoding='utf-8'
        )
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s [in %(pathname)s:%(lineno)d]')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.info(f"Logger initialized for file '{log_file_path}' with level: {logging.getLevelName(logger.level)}")
    
    # --- Настройка БД ---
    engine = create_engine(f"sqlite:///{config['DB']['db']}")
    Session = sessionmaker(bind=engine)
    Base.metadata.create_all(engine)
    
    # --- Сохраняем важные объекты в контекст приложения ---
    app.config['DB_SESSION'] = Session
    app.config['LOGGER'] = logger 

    # --- НАСТРОЙКА FLASK-ADMIN ---
    admin_session = Session()
    admin = Admin(app, name='Ланч в подарок', template_mode='bootstrap3', index_view=MyAdminIndexView(name='Главная'))
    
    admin.add_view(AdminModelView(Guests, admin_session, name='Гости', endpoint='guests_admin'))
    admin.add_view(CouponAdminView(Coupons, admin_session, name='Купоны', endpoint='coupons_admin'))
    admin.add_view(CheckAdminView(Checks, admin_session, name='Чеки', endpoint='checks_admin'))
    admin.add_view(DishAdminView(Dishes, admin_session, name='Блюда', endpoint='dishes_admin'))
    admin.add_view(LogoutView(name='Выйти', endpoint='admin_logout'))


    # --- ИМПОРТ РОУТОВ И РЕГИСТРАЦИЯ РОУТА ЛОГИНА АДМИНА ---
    with app.app_context():
        import routes
        
        @app.route('/admin/login', methods=['GET', 'POST'])
        def admin_login():
            if request.method == 'POST':
                username = request.form.get('username')
                password = request.form.get('password')
                ADMIN_USER = config.get('Admin', 'username')
                ADMIN_PASS = config.get('Admin', 'password')
                if username == ADMIN_USER and password == ADMIN_PASS:
                    session['admin_logged_in'] = True
                    return redirect(url_for('admin.index'))
                else:
                    return render_template('admin/login.html', error="Неверный логин или пароль")
            return render_template('admin/login.html')

    return app
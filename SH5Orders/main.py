from app import app, logger, config, sh5_engine, settings_engine
from sqlalchemy.orm import Session
from SH5_models import *
from SettingsModels import *
import view, api_goods_view, api_users_view, api_roles_view, api_templates_view, api_template_view, api_order_view, \
    api_orders_view, api_settings_notifications_view

if __name__ == '__main__':
    try:
        SettingsBase.metadata.create_all(settings_engine)
        SH5Base.metadata.create_all(sh5_engine)

        try:
            with Session(settings_engine) as session:
                # 1. Создаем/сбрасываем замок обновления
                lock_status = session.query(DBSTATUS).filter(DBSTATUS.name == 'update_lock').first()
                if not lock_status:
                    # Если замка нет, создаем его
                    session.add(DBSTATUS(name='update_lock', status='idle'))
                else:
                    # Если замок есть, принудительно сбрасываем его на случай,
                    # если сервер упал во время предыдущего обновления
                    lock_status.status = 'idle'
                    session.add(lock_status)
                
                # 2. Создаем статусы для других сущностей, если их нет
                existing_statuses = {row[0] for row in session.query(DBSTATUS.name).all()}
                required_statuses = {'goods', 'measure_units', 'categories', 'departments', 'divisions', 'sale_units'}
                
                for status_name in required_statuses:
                    if status_name not in existing_statuses:
                        session.add(DBSTATUS(name=status_name, status='idle')) # status 'idle' по умолчанию
                
                # 3. Создаем админа и роль, если их нет
                role = session.query(USERS_ROLES).filter(USERS_ROLES.name == 'admin').first()
                if role is None:
                    role = USERS_ROLES(name='admin')
                    session.add(role)
                
                admin = session.query(USERS).filter(USERS.name == 'admin').first()
                if admin is None:
                    # Важно: нужно получить id роли после ее добавления
                    session.flush() # Отправляем запрос на добавление роли, чтобы получить ее id
                    session.add(USERS(
                        name='admin',
                        role_id=role.id, # Используем role_id
                        password='admin'))
                        
                session.commit()
        except Exception as e:
            logger.error(f'Could not connect or initialize database: {str(e)}')
            exit(1)

        app.run(host=config['Service']['host'], port=config['Service']['port'], use_reloader=False)
    except Exception as e:
        logger.error(str(e))

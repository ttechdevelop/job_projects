import datetime
from flask import request, Response, jsonify
from sqlalchemy.exc import OperationalError

from app import app, logger, sh5_engine, sh_api, settings_engine
from flask_login import login_required
from sqlalchemy.orm import Session
from SH5_models import *
from SettingsModels import *
import json



@app.route('/api/goods/status', methods=['GET'])
@login_required
def api_update_status():
    """Отдает текущий статус блокировки и время последних обновлений."""
    with Session(settings_engine) as session:
        lock_status = session.query(DBSTATUS.status).filter(DBSTATUS.name == 'update_lock').scalar()
        
        # Получаем все статусы, кроме самого замка
        update_statuses = [status.to_json() for status in session.query(DBSTATUS).filter(DBSTATUS.name != 'update_lock').all()]
        
        return jsonify({
            'db_lock': lock_status or 'idle',
            'last_update': update_statuses
        }), 200


def run_update_action(action_name):
    """Выполняет запрошенное действие по обновлению данных."""
    # Словарь, который связывает имя действия с функцией API и именем статуса в БД
    actions_map = {
        'update_goods_categories': (sh_api.GoodsCategories, 'categories'),
        'update_buh_categories': (sh_api.BGoodsCategories, 'categories'),
        'update_measure_units': (sh_api.MGroups, 'measure_units'),
        'update_sale_units': (sh_api.SUnits, 'sale_units'),
        'update_divisions': (sh_api.Divisions, 'divisions'),
        'update_departments': (sh_api.Departments, 'departments'),
    }
    
    # Модели SQLAlchemy, соответствующие сущностям
    models_map = {
        'goods': GOODS, 'goods_groups': GOODS_GROUPS, 'categories': GOODS_CATEGORIES,
        'buh_categories': GOODS_BCATEGORIES, 'measure_units': MGROUP, 'munit': MUNIT,
        'sale_units': SUNITS, 'divisions': DIVISIONS, 'departments': DEPARTMENTS,
    }

    if action_name == 'update_goods':
        # Особая логика для товаров, т.к. там несколько шагов
        update_goods_logic()
        update_status_timestamp('goods')
    elif action_name == 'update_measure_units':
        # Особая логика для единиц измерения
        update_munits_logic()
        update_status_timestamp('measure_units')
    elif action_name == 'update_goods_categories':
        # Объединенная логика для категорий
        update_categories_logic()
        update_status_timestamp('categories')
    else:
        # Общая логика для простых справочников
        api_func, status_name = {
            'update_sale_units': (sh_api.SUnits, 'sale_units'),
            'update_divisions': (sh_api.Divisions, 'divisions'),
            'update_departments': (sh_api.Departments, 'departments'),
        }[action_name]
        
        model = {
            'update_sale_units': SUNITS,
            'update_divisions': DIVISIONS,
            'update_departments': DEPARTMENTS,
        }[action_name]

        update_simple_directory(api_func, model)
        update_status_timestamp(status_name)


def update_simple_directory(api_function, model_class):
    """Обновляет простой справочник (одна таблица)."""
    items_from_api = api_function()
    with Session(sh5_engine) as session:
        for item_data in items_from_api:
            instance = session.query(model_class).filter(model_class.rid == item_data['rid']).first()
            if instance is None:
                instance = model_class()
            instance.from_json(data=item_data)
            session.add(instance)
        session.commit()

def update_goods_logic():
    """Сложная логика обновления товаров и их групп."""
    ggroups = sh_api.GGroups()
    with Session(sh5_engine) as session:
        # Первый проход: создаем все группы без родителей, чтобы избежать FK constraint ошибок
        for item in ggroups:
            group = session.query(GOODS_GROUPS).filter(item['rid'] == GOODS_GROUPS.rid).first()
            if group is None:
                g = GOODS_GROUPS().from_json(data=item)
                g.parentRId = None
                session.add(g)
        session.commit()

        # Второй проход: обновляем данные и устанавливаем родителей
        for item in ggroups:
            group = session.query(GOODS_GROUPS).filter(item['rid'] == GOODS_GROUPS.rid).first()
            group.from_json(data=item) # Обновляем данные, включая parentRId
            session.add(group)
        session.commit()

        # Третий проход: обновляем товары по группам
        for item in ggroups:
            logger.debug(f"Updating goods for group: {item['name']}")
            for element in sh_api.Goods(rid=item['rid']):
                product = session.query(GOODS).filter(element['rid'] == GOODS.rid).first()
                if product is None:
                    product = GOODS()
                product.from_json(data=element)
                session.add(product)
        session.commit()

def update_munits_logic():
    """Сложная логика обновления единиц измерения."""
    mgroups = sh_api.MGroups()
    munits = sh_api.MUnits()
    with Session(sh5_engine) as session:
        # Сначала Ед.Изм., т.к. MGROUP на них ссылается (base_unit_rid)
        for item in munits:
            munit = session.query(MUNIT).filter(item['rid'] == MUNIT.rid).first()
            if munit is None: munit = MUNIT()
            munit.from_json(data=item)
            session.add(munit)
        session.commit()
        # Затем Группы Ед.Изм.
        for item in mgroups:
            mgroup = session.query(MGROUP).filter(item['rid'] == MGROUP.rid).first()
            if mgroup is None: mgroup = MGROUP()
            mgroup.from_json(data=item)
            session.add(mgroup)
        session.commit()

def update_categories_logic():
    """Обновляет и обычные, и бухгалтерские категории."""
    update_simple_directory(sh_api.GoodsCategories, GOODS_CATEGORIES)
    update_simple_directory(sh_api.BGoodsCategories, GOODS_BCATEGORIES)


def update_status_timestamp(status_name):
    """Обновляет временную метку для указанного статуса."""
    with Session(settings_engine) as session:
        dbstatus = session.query(DBSTATUS).filter(DBSTATUS.name == status_name).first()
        if dbstatus:
            dbstatus.last_update = datetime.datetime.now()
            session.add(dbstatus)
            session.commit()


@app.route('/api/goods', methods=['POST'])
@login_required
def api_goods():
    """Основной обработчик для всех действий по обновлению."""
    action = request.json.get('action')
    if not action:
        return Response(json.dumps({'error': 'No action specified'}), status=400, mimetype='application/json')

    # --- Атомарный захват замка ---
    with Session(settings_engine) as session:
        try:
            # Блокируем строку в БД, чтобы другие процессы ждали
            lock_row = session.query(DBSTATUS).filter(DBSTATUS.name == 'update_lock').with_for_update().one()
            
            if lock_row.status == 'processing':
                return Response('Database is already updating by another process.', status=429) # 429 Too Many Requests
            
            lock_row.status = 'processing'
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Could not acquire lock: {e}")
            return Response("Failed to acquire database lock.", status=500)
    
    # --- Выполнение длительной задачи ---
    try:
        run_update_action(action)
        return Response(f"Action '{action}' completed successfully.", status=200)
    except Exception as e:
        logger.error(f"An error occurred during update action '{action}': {str(e)}")
        return Response(str(e), status=500)
    finally:
        # --- Гарантированное освобождение замка ---
        with Session(settings_engine) as session:
            try:
                lock_row = session.query(DBSTATUS).filter(DBSTATUS.name == 'update_lock').one()
                lock_row.status = 'idle'
                session.commit()
            except Exception as e:
                logger.error(f"CRITICAL: Could not release lock: {e}")



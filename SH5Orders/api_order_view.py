import asyncio
from datetime import datetime
from itertools import groupby

from flask import request, Response, jsonify, url_for

from app import app, logger, settings_engine, sh5_engine, sh_api, telegram_app
from flask_login import login_required
from sqlalchemy.orm import Session
from SettingsModels import *
from SH5_models import *
import json


@app.route('/api/order/<template_id>', methods=['POST', 'GET'])
@login_required
async def api_order(template_id=None):
    dataset = {}
    try:
        if request.method == 'POST':
            if 'action' not in request.json:
                return Response(json.dumps({'error': 'No action specified'}), status=400, mimetype='application/json')
            elif request.json['action'] == 'get_good':
                with Session(sh5_engine) as session:
                    good = session.query(GOODS).filter(GOODS.rid == request.json['id']).first()
                    if good is None:
                        return Response('good not found', 404)
                    return jsonify(good.to_json())
            elif request.json['action'] == 'order':
                if len(request.json['items']) == 0:
                    return Response(json.dumps({'error': 'No items specified'}), status=400)
                doc = sh_api.ModODoc(
                    department_id=request.json['items'][0]['department_id'],
                    sale_unit_id=request.json['sunit_id'],
                    items=request.json['items'],
                    agent_id=request.json['department_id'],
                    comment=request.json['comment'],
                    doc_date=request.json['date']
                )
                with Session(settings_engine) as session:
                    session.add(ORDERS(
                        rid=doc['rid'],
                        date=datetime.strptime(doc['date'], "%Y-%m-%d").date(),
                        department_id=doc['department_id'],
                        agent_id=doc['agent_id']
                    ))
                    session.commit()
                    logger.debug(f"Заявка создана: {doc['rid']}")
                    try:
                        order = sh_api.ODoc(rid=doc['rid'])
                        message = f"    ___  Заявка <b>{order['rid']}</b>  ____ \n" \
                                  f"Дата: <b>{order['doc_date']}</b>\n" \
                                  f"Заказчик: <b>{order['agent_name']}</b>\n" \
                                  f"Комментарий: <i>{order['FF_comment'] if order['FF_comment'] else ''}</i>\n" \
                                  f"    _____________________________   \n"
                        for item in order['goods']:
                            message += f"{item['name']} <b>{item['quantity']}</b> {item['measure_name']}\n"

                        channels = session.query(CHANNELS_DEPARTMENTS.columns.channel_id).filter(
                            CHANNELS_DEPARTMENTS.columns.department_id == request.json['items'][0][
                                'department_id']).all()
                        for channel in channels:
                            async with telegram_app:
                                await telegram_app.bot.send_message(
                                    channel[0],
                                    text=f'{message}',
                                    parse_mode='HTML'
                                )
                                await asyncio.sleep(2)
                    except Exception as e:
                        logger.error(str(e))
                return Response(f"Заявка создана: {doc['rid']}", status=200)
            else:
                return Response('Invalid request', 400)
        with Session(sh5_engine) as session:
            dataset['sunits'] = [sunit.to_json() for sunit in session.query(SUNITS).order_by(SUNITS.name).all()]
            dataset['departs'] = [depart.to_json() for depart in
                                  session.query(DEPARTMENTS).order_by(DEPARTMENTS.name).all()]
            dataset['munits'] = [munit.to_json() for munit in session.query(MUNIT).all()]
            # dataset['goods'] = [good.to_json() for good in session.query(GOODS).all()]
        with Session(settings_engine) as session:
            template = session.query(TEMPLATES).filter(TEMPLATES.id == template_id).first()
            if template is None:
                return Response('template not found', 404)
            dataset['template'] = template.to_json()
            users = session.query(USERS).filter(USERS.deleted == 0).all()
            dataset['users'] = [user.to_json() for user in users]
            items = session.query(ITEMS).filter(ITEMS.template_id == template_id).all()
            dataset['items'] = [item.to_json() for item in items]
            with Session(sh5_engine) as session:
                for item in dataset['items']:
                    try:
                        i = session.query(GOODS).filter(GOODS.rid == item['goods_id']).first().to_json()
                        if i is not None:
                            item['name'] = i['name']
                            item['category_name'] = i['category_name']
                            item['munits'] = i['munits']
                            item['group_name'] = i['group_name']
                    except Exception as e:
                        item['name'] = None
                        item['category_name'] = None
                        item['munits'] = None
                        item['group_name'] = None
                    try:
                        item['munit_name'] = session.query(MUNIT.name).filter(MUNIT.rid == item['munit_id']).scalar()
                    except:
                        item['munit_name'] = None
                    try:
                        item['department_name'] = session.query(DEPARTMENTS.name).filter(
                            DEPARTMENTS.rid == item['department_id']).scalar()
                    except:
                        item['department_name'] = None
        return jsonify(dataset)
    except Exception as e:
        logger.error(str(e))
        return Response(str(e), status=500)

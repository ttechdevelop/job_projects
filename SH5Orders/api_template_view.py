from flask import request, Response, jsonify, url_for, redirect
from datetime import datetime

from sqlalchemy import and_
from sqlalchemy.exc import DataError

from app import app, logger, settings_engine, sh5_engine, sh_api
from flask_login import login_required
from sqlalchemy.orm import Session
from SettingsModels import *
from SH5_models import *
import json
from openpyxl import load_workbook


@app.route('/api/template/<template_id>', methods=['POST', 'GET'])
@login_required
def api_template(template_id=None):
    def allowed_file(filename):
        return '.' in filename and \
            filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

    dataset = {}
    try:
        if request.method == 'POST':
            if not request.is_json:
                try:
                    if 'file' not in request.files:
                        logger.error('No file part')
                        return Response('No file part', status=500)
                    file = request.files['file']
                    logger.debug(f"got file: {request.files['file'].filename.encode('utf-8').decode('utf-8')}")
                except Exception as e:
                    logger.error(
                        f"can't open {request.files['file'].filename.encode('utf-8').decode('utf-8')}: {str(e)}")
                    return Response(
                        f"can't open {request.files['file'].filename.encode('utf-8').decode('utf-8')}: {str(e)}",
                        status=500)
                # If the user does not select a file, the browser submits an
                # empty file without a filename.
                if file.filename == '':
                    logger.error('No selected file')
                    return Response('No selected file', status=500)
                if not (file and allowed_file(file.filename)):
                    logger.error('Invalid file type')
                    return Response('Invalid file type', status=400)
                file.save(f"{app.config['UPLOAD_FOLDER']}/{datetime.now().strftime('%Y-%m-%d') + file.filename}")
                logger.debug(
                    f"file saved: {app.config['UPLOAD_FOLDER']}/{datetime.now().strftime('%Y-%m-%d') + file.filename}")
                try:
                    errors = {}
                    wb = load_workbook(
                        f"{app.config['UPLOAD_FOLDER']}/{datetime.now().strftime('%Y-%m-%d') + file.filename}")
                    with Session(settings_engine) as settings_session:
                        for (ws_idx, worksheet) in enumerate(wb.worksheets):
                            errors[f"{ws_idx}: {worksheet.title}"] = []
                            for (row_idx, row) in enumerate(worksheet.values):
                                try:
                                    with Session(sh5_engine) as sh5_session:
                                        # skip empty lines
                                        if row[0] is None:
                                            continue
                                        good = sh5_session.query(GOODS).filter(GOODS.rid == row[0]).first()
                                        if good is None:
                                            errors[f"{ws_idx}: {worksheet.title}"].append(
                                                f"Строка {row_idx}: Не найден товар с кодом: {row[0]}")
                                            continue
                                        info = sh_api.GoodsItem(row[0])
                                        good.munits = []
                                        if 'munits' in info:
                                            for munit in info['munits']:
                                                if munit['rid'] not in [m.rid for m in good.munits]:
                                                    m = sh5_session.query(MUNIT).filter(
                                                        MUNIT.rid == munit['rid']).first()
                                                    if m is not None:
                                                        good.munits.append(m)
                                        good.measure_rid = good.order_measure_rid
                                        sh5_session.add(good)
                                        sh5_session.commit()
                                        if settings_session.query(ITEMS).filter(and_(
                                                ITEMS.goods_id == row[0],
                                                ITEMS.template_id == template_id)).first() is None:
                                            settings_session.add(ITEMS(
                                                goods_id=row[0],
                                                template_id=template_id,
                                                munit_id=good.measure_rid
                                            ))
                                except DataError as e:
                                    logger.debug(f"{ws_idx}: {worksheet.title}, row {row_idx} ошибка: неверный код товара {row[0]}")
                                    errors[f"{ws_idx}: {worksheet.title}"].append(
                                        f"row {row_idx} вызвал ошибку: неверный код товара {row[0]}")
                                except Exception as e:
                                    logger.debug(f"{ws_idx}: {worksheet.title}, row {row_idx} error: {str(e)}")
                                    errors[f"{ws_idx}: {worksheet.title}"].append(
                                        f"row {row_idx} вызвал ошибку: {str(e)[:50]}")
                        if any([len(errors[row]) > 0 for row in errors]):
                            if request.form.get('ignore_errors'):
                                settings_session.commit()
                            return jsonify(errors), 500
                        else:
                            settings_session.commit()
                except Exception as e:
                    logger.error(str(e))
                    return Response(f"{str(e)}", status=500)
            else:
                if 'action' not in request.json:
                    return Response(json.dumps({'error': 'No action specified'}), status=400,
                                    mimetype='application/json')
                if request.json['action'] == 'edit_template_name':
                    with Session(settings_engine) as session:
                        template = session.query(TEMPLATES).filter(TEMPLATES.id == request.json['id']).first()
                        if template is None:
                            return Response('template not found', 404)
                        template.name = request.json['name']
                        session.add(template)
                        session.commit()
                elif request.json['action'] == 'delete_template':
                    with Session(settings_engine) as session:
                        template = session.query(TEMPLATES).filter(TEMPLATES.id == request.json['id']).first()
                        if template is None:
                            return Response('template not found', 404)
                        session.delete(template)
                        session.commit()
                elif request.json['action'] == 'add_template':
                    with Session(settings_engine) as session:
                        session.add(TEMPLATES(name=request.json['name']))
                        session.commit()
                elif request.json['action'] == 'set_department':
                    with Session(settings_engine) as session:
                        template = session.query(TEMPLATES).filter(TEMPLATES.id == request.json['id']).first()
                        if template is None:
                            return Response('template not found', 404)
                        template.department_id = request.json['department_id']
                        session.add(template)
                        session.commit()
                elif request.json['action'] == 'set_sunit':
                    with Session(settings_engine) as session:
                        template = session.query(TEMPLATES).filter(TEMPLATES.id == request.json['id']).first()
                        if template is None:
                            return Response('template not found', 404)
                        template.sunit_id = request.json['sunit_id']
                        session.add(template)
                        session.commit()
                elif request.json['action'] == 'add_item':
                    with Session(settings_engine) as session:
                        template = session.query(TEMPLATES).filter(TEMPLATES.id == request.json['id']).first()
                        if template is None:
                            return Response('template not found', 404)
                        template.items.append(
                            ITEMS(
                                goods_id=request.json['good_rid'],
                                department_id=request.json['department_id'],
                                munit_id=request.json['munit_id'],
                                amount=request.json['amount']
                            )
                        )
                        session.add(template)
                        session.commit()
                elif request.json['action'] == 'delete_item':
                    with Session(settings_engine) as session:
                        template = session.query(TEMPLATES).filter(TEMPLATES.id == request.json['template_id']).first()
                        if template is None:
                            return Response('template not found', 404)
                        for item in template.items:
                            if item.id == request.json['item_id']:
                                template.items.remove(item)
                        session.add(template)
                        session.commit()
                elif request.json['action'] == 'edit_item':
                    with Session(settings_engine) as session:
                        template = session.query(TEMPLATES).filter(TEMPLATES.id == request.json['template_id']).first()
                        if template is None:
                            return Response('template not found', 404)
                        for item in template.items:
                            if item.id == request.json['item']['id']:
                                item.department_id = request.json['item']['department_id']
                                item.munit_id = request.json['item']['munit_id']
                                item.amount = request.json['item']['amount']
                        session.add(template)
                        session.commit()
                elif request.json['action'] == 'get_good':
                    with Session(sh5_engine) as session:
                        good = session.query(GOODS).filter(GOODS.rid == request.json['id']).first()
                        if good is None:
                            return Response('good not found', 404)
                        info = sh_api.GoodsItem(rid=request.json['id'])
                        if 'munits' in info:
                            for munit in info['munits']:
                                if munit['rid'] not in [m.rid for m in good.munits]:
                                    m = session.query(MUNIT).filter(MUNIT.rid == munit['rid']).first()
                                    if m is not None:
                                        good.munits.append(m)
                                        session.add(good)
                        session.commit()
                        good.measure_rid = good.order_measure_rid
                        return jsonify(good.to_json())
                else:
                    return Response('Invalid request', 400)
        with Session(sh5_engine) as session:
            dataset['sunits'] = [sunit.to_json() for sunit in session.query(SUNITS).order_by(SUNITS.name).all()]
            dataset['departs'] = [depart.to_json() for depart in
                                  session.query(DEPARTMENTS).order_by(DEPARTMENTS.name).all()]
            dataset['munits'] = [munit.to_json() for munit in session.query(MUNIT).all()]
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

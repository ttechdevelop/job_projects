from flask import request, Response, jsonify, url_for

from api_users_view import users
from app import app, logger, settings_engine
from flask_login import login_required
from sqlalchemy.orm import Session
from SettingsModels import *
import json


@app.route('/api/templates', methods=['POST', 'GET'])
@login_required
def api_templates():
    dataset = {}
    try:
        if request.method == 'POST':
            if 'action' not in request.json:
                return Response(json.dumps({'error': 'No action specified'}), status=400, mimetype='application/json')
            if request.json['action'] == 'duplicate_template':
                with Session(settings_engine) as session:
                    template = session.query(TEMPLATES).filter(TEMPLATES.id == request.json['id']).first()
                    if template is None:
                        return Response('template not found', 404)
                    session.add(TEMPLATES(
                        name=f"Копия: {template.name}",
                        department_id=template.department_id,
                        sunit_id=template.sunit_id,
                        items=[
                            ITEMS(
                                goods_id=item.goods_id,
                                department_id=item.department_id,
                                munit_id=item.munit_id,
                                amount=item.amount
                            ) for item in template.items
                        ],
                        users=[user for user in template.users]
                    )
                    )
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
            elif request.json['action'] == 'modify_users':
                with Session(settings_engine) as session:
                    template = session.query(TEMPLATES).filter(TEMPLATES.id == request.json['id']).first()
                    if template is None:
                        return Response('template not found', 404)
                    for u in request.json['users']:
                        user = session.query(USERS).filter(USERS.id == u['id']).first()
                        if user is None:
                            return Response('user not found', 404)
                        if user not in template.users:
                            template.users.append(user)
                    for u in template.users:
                        if u.id not in [user['id'] for user in request.json['users']]:
                            template.users.remove(u)
                    session.add(template)
                    session.commit()
            else:
                return Response('Invalid request', 400)
        with Session(settings_engine) as session:
            dataset['users'] = [user.to_json() for user in session.query(USERS).filter(USERS.deleted == 0).all()]
            templates = [template.to_json() for template in session.query(TEMPLATES).all()]
            for template in templates:
                template['URL'] = url_for('template', template_id=template['id'])
                template['Order_URL'] = url_for('order', template_id=template['id'])
            dataset['templates'] = templates
        return jsonify(dataset)
    except Exception as e:
        logger.error(str(e))
        return Response(str(e), status=500)

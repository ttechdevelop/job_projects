from flask import request, Response, jsonify
from app import app, logger, settings_engine
from flask_login import login_required
from sqlalchemy.orm import Session
from SettingsModels import *
import json


@app.route('/api/roles', methods=['POST', 'GET'])
@login_required
def api_roles():
    dataset = {}
    try:
        if request.method == 'POST':
            if 'action' not in request.json:
                return Response(json.dumps({'error': 'No action specified'}), status=400, mimetype='application/json')
            if request.json['action'] == 'delete_role':
                with Session(settings_engine) as session:
                    role = session.query(USERS_ROLES).filter(USERS_ROLES.id == request.json['id']).first()
                    if role is None:
                        return Response('Role not found', 404)
                    role.deleted = 1
                    session.add(role)
                    session.commit()
            elif request.json['action'] == 'edit_role':
                with Session(settings_engine) as session:
                    role = session.query(USERS_ROLES).filter(USERS_ROLES.id == request.json['id']).first()
                    if role is None:
                        return Response('Role not found', 404)
                    role.name = request.json['name']
                    session.add(role)
                    session.commit()
            elif request.json['action'] == 'add_role':
                with Session(settings_engine) as session:
                    session.add(USERS_ROLES(name=request.json['name']))
                    session.commit()
            else:
                return Response('Invalid request', 400)
        with Session(settings_engine) as session:
            roles = session.query(USERS_ROLES).filter(USERS_ROLES.deleted == 0).all()
            dataset['roles'] = [role.to_json() for role in roles]
        return jsonify(dataset)
    except Exception as e:
        logger.error(str(e))
        return Response(str(e), status=500)

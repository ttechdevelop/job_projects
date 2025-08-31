from flask import render_template, request, redirect, url_for, send_from_directory, Response, jsonify
from app import app, logger, settings_engine, sh5_engine, sh_api
from flask_login import login_required
from sqlalchemy.orm import Session
from SettingsModels import *
import json


@app.route('/api/users', methods=['POST', 'GET'])
@login_required
def users():
    dataset = {}
    try:
        if request.method == 'POST':
            if 'action' not in request.json:
                return Response(json.dumps({'error': 'No action specified'}), status=400, mimetype='application/json')
            if request.json['action'] == 'edit_user_role':
                with Session(settings_engine) as session:
                    user = session.query(USERS).filter(USERS.id == request.json['user_id']).first()
                    if user is None:
                        return Response('User does not exist', 404)
                    user.role_id = request.json['role_id']
                    session.add(user)
                    session.commit()
            elif request.json['action'] == 'edit_password':
                with Session(settings_engine) as session:
                    user = session.query(USERS).filter(USERS.id == request.json['id']).first()
                    if user is None:
                        return Response('User not found', 404)
                    user.set_password(password=request.json['password'])
                    session.add(user)
                    session.commit()
            elif request.json['action'] == 'add_user':
                with Session(settings_engine) as session:
                    role = session.query(USERS_ROLES).first()
                    if role is None:
                        return Response('Role does not exist', 404)
                    session.add(USERS(
                        name=request.json['name'],
                        role=role.id,
                        password=''))
                    session.commit()
            elif request.json['action'] == 'delete_user':
                with Session(settings_engine) as session:
                    user = session.query(USERS).filter(USERS.id == request.json['id']).first()
                    if user is None:
                        return Response('User not found', 404)
                    user.deleted = 1
                    session.add(user)
                    session.commit()
            elif request.json['action'] == 'edit_name':
                with Session(settings_engine) as session:
                    user = session.query(USERS).filter(USERS.id == request.json['id']).first()
                    if user is None:
                        return Response('User not found', 404)
                    user.name = request.json['name']
                    session.add(user)
                    session.commit()
            else:
                return Response('Invalid request', 400)
        with Session(settings_engine) as session:
            users = session.query(USERS).filter(USERS.deleted == 0).all()
            roles = session.query(USERS_ROLES).filter(USERS_ROLES.deleted == 0).all()
            dataset['users'] = [user.to_json() for user in users]
            dataset['roles'] = [role.to_json() for role in roles]
        return jsonify(dataset)
    except Exception as e:
        logger.error(str(e))
        return Response(str(e), status=500)

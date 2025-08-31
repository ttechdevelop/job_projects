from flask import request, Response, jsonify, url_for
from sqlalchemy import and_

from app import app, logger, settings_engine, sh5_engine
from flask_login import login_required
from sqlalchemy.orm import Session
from SettingsModels import *
from SH5_models import *
import json


@app.route('/api/notifications', methods=['POST', 'GET'])
@login_required
def api_notifications():
    dataset = {}
    try:
        if request.method == 'POST':
            if 'action' not in request.json:
                return Response(json.dumps({'error': 'No action specified'}), status=400, mimetype='application/json')
            elif request.json['action'] == 'modify_departments':
                with Session(settings_engine) as session:
                    for department in request.json['departments']:
                        record = session.query(CHANNELS_DEPARTMENTS).filter(
                            and_(CHANNELS_DEPARTMENTS.columns.channel_id == request.json['channel_id'],
                                 CHANNELS_DEPARTMENTS.columns.department_id == department)).first()
                        if record is None:
                            session.execute(
                                CHANNELS_DEPARTMENTS.insert().values(
                                    channel_id=request.json['channel_id'],
                                    department_id=department)
                            )
                    session.execute(CHANNELS_DEPARTMENTS.delete().where(
                        and_(CHANNELS_DEPARTMENTS.columns.channel_id == request.json['channel_id'],
                             CHANNELS_DEPARTMENTS.columns.department_id.not_in(request.json['departments']))))
                    session.commit()
            elif request.json['action'] == 'delete_channel':
                with Session(settings_engine) as session:
                    session.execute(CHANNELS_DEPARTMENTS.delete().where(
                        CHANNELS_DEPARTMENTS.columns.channel_id == request.json['channel_id']))
                    for channel in session.query(TG_CHANNELS).filter(
                            TG_CHANNELS.channel_id == request.json['channel_id']).all():
                        session.delete(channel)
                    session.commit()
            else:
                return Response('Invalid request', 400)
        with Session(sh5_engine) as session:
            dataset['departments'] = [depart.to_json() for depart in session.query(DEPARTMENTS).all()]
        with Session(settings_engine) as session:
            dataset['channels'] = [channel.to_json() for channel in session.query(TG_CHANNELS).all()]
            for channel in dataset['channels']:
                channel['departments'] = []
                for department_id in session.query(CHANNELS_DEPARTMENTS.columns.department_id).filter(
                        CHANNELS_DEPARTMENTS.columns.channel_id == channel['channel_id']).all():
                    channel['departments'].append(
                        next(depart for depart in dataset['departments'] if depart['rid'] == department_id[0])
                    )
        return jsonify(dataset)
    except Exception as e:
        logger.error(str(e))
        return Response(str(e), status=500)

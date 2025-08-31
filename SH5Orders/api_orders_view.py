from flask import request, Response, jsonify, url_for
from app import app, logger, settings_engine, sh5_engine, sh_api
from flask_login import login_required
from sqlalchemy.orm import Session
import json
from paginator import Paginator

from SettingsModels import *
from SH5_models import *


@app.route('/api/orders', methods=['POST'])
@login_required
def api_orders():
    dataset = {}
    try:
        if 'action' not in request.json:
            return Response(json.dumps({'error': 'No action specified'}), status=400, mimetype='application/json')
        if request.json['action'] == 'get_order':
            order = sh_api.ODoc(rid=request.json['rid'])
            return jsonify(order)
        with Session(sh5_engine) as session:
            dataset['departments'] = [department.to_json() for department in session.query(DEPARTMENTS).all()]
        with Session(settings_engine) as session:
            query = session.query(ORDERS)
            page = Paginator(
                query.order_by(ORDERS.date),
                per_page_limit=10,
                allow_empty_first_page=True,
                optional_count_query_set=session.query(ORDERS.id).select_from(query.subquery())).page(
                request.json['page_data']['number'])
            dataset['page_data'] = {
                "start_index": page.start_index,
                "end_index": page.end_index,
                "next_page_number": page.next_page_number,
                "previous_page_number": page.previous_page_number,
                "number": page.number,
                "paginator": {
                    "count": page.paginator.count,
                    "total_pages": page.paginator.total_pages,
                    "per_page_limit": page.paginator.per_page_limit
                },
            }
            dataset['orders'] = [order.to_json() for order in page.object_list]
            for order in dataset['orders']:
                order['date'] = order['date'].strftime("%Y-%m-%d")
        return jsonify(dataset)
    except Exception as e:
        logger.error(str(e))
        return Response(str(e), status=500)

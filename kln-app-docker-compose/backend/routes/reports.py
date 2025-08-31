from flask import Blueprint, request, jsonify, session
from sqlalchemy import func, case, and_
from sqlalchemy.orm import aliased
from datetime import datetime, timedelta
from models import db, Results, Users, Restaurants, Attempts, Checklists, Questions


reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/api/reports', methods=['POST'])
def get_reports():
    data = request.get_json()

    date_start = data.get('date_start')
    date_end = data.get('date_end')
    user_ids = data.get('user_id', []) or []
    restaurant_ids = data.get('restaurant_id', []) or []
    checklist_ids = data.get('checklist_id', []) or []

    if not date_start or not date_end:
        return jsonify({'msg': 'Укажите даты'}), 400

    start_date = datetime.strptime(date_start, "%Y-%m-%d")
    end_date = datetime.strptime(date_end, "%Y-%m-%d") + timedelta(days=1)

    role = session.get('role')
    manager_restaurants = session.get('restaurants', []) if role == '3' else None

    waiter = aliased(Users)
    manager = aliased(Users)

    query = db.session.query(
        func.any_value(waiter.russian_name).label("russianname"),
        func.any_value(manager.russian_name).label("manager"),
        Attempts.time.label("start_time"),
        func.max(Results.time).label("end_time"),
        func.any_value(Restaurants.name).label("restaurantname"),
        func.any_value(Checklists.checklist_name).label("check_name"),
        func.sum(
            case((Results.mark == 1, Questions.max_value), else_=0)
        ).label("mark"),
        func.sum(Questions.max_value).label("max_value")
    ).select_from(Results
    ).join(waiter, Results.user == waiter.id
    ).join(manager, Results.manager == manager.id
    ).join(Restaurants, Results.restaurant == Restaurants.id
    ).join(Attempts, Results.attempt == Attempts.id
    ).join(Checklists, Results.checklist == Checklists.id
    ).join(Questions, Results.question == Questions.id
    ).filter(
        Attempts.time >= start_date,
        Attempts.time < end_date
    )

    if role == '3' and manager_restaurants:
        query = query.filter(Results.restaurant.in_(manager_restaurants))
    if isinstance(user_ids, list) and user_ids:
        query = query.filter(Results.user.in_(user_ids))
    if isinstance(restaurant_ids, list) and restaurant_ids:
        query = query.filter(Results.restaurant.in_(restaurant_ids))
    if isinstance(checklist_ids, list) and checklist_ids:
        query = query.filter(Results.checklist.in_(checklist_ids))

    query = query.group_by(Results.attempt)

    results = query.all()
    output = []
    for row in results:
        datetime_range = f"{row.start_time.strftime('%d.%m.%Y %H:%M')} - {row.end_time.strftime('%H:%M')}"
        output.append({
            "russianname": row.russianname,
            "manager": row.manager,
            "time": datetime_range,
            "restaurantname": row.restaurantname,
            "check_name": row.check_name,
            "score_percent": round((row.mark or 0) * 100 / (row.max_value or 1), 2)
        })

    return jsonify(output), 200

from flask import Blueprint, request, send_file, jsonify
from sqlalchemy.orm import aliased
from sqlalchemy import func, case, cast, Date
from io import BytesIO
import pandas as pd
from datetime import datetime, timedelta
from models import db, Results, Users, Restaurants, Attempts, Checklists, Questions


results_bp = Blueprint('results', __name__)

@results_bp.route('/api/results', methods=['POST'])
def get_results():
    data = request.get_json()

    date_start = data.get('date_start')
    date_end = data.get('date_end')
    user_ids = data.get('user_id') or []
    restaurant_ids = data.get('restaurant_id') or []

    if not date_start or not date_end:
        return jsonify({'msg': 'Укажите диапазон дат'}), 400

    start = datetime.strptime(date_start, "%Y-%m-%d")
    end = datetime.strptime(date_end, "%Y-%m-%d") + timedelta(days=1)

    waiter = aliased(Users)

    query = db.session.query(
        Results.id,
        Results.time,
        waiter.russian_name.label('user'),
        Restaurants.name.label('restaurant'),
        Checklists.checklist_name.label('checklist'),
        Questions.question_text.label('question'),
        Results.mark
    ).join(waiter, Results.user == waiter.id
    ).join(Restaurants, Results.restaurant == Restaurants.id
    ).join(Checklists, Results.checklist == Checklists.id
    ).join(Questions, Results.question == Questions.id
    ).join(Attempts, Results.attempt == Attempts.id
    ).filter(Attempts.time >= start, Attempts.time < end)

    if user_ids:
        query = query.filter(Results.user.in_(user_ids))
    if restaurant_ids:
        query = query.filter(Results.restaurant.in_(restaurant_ids))

    results = query.all()

    output = []
    for row in results:
        output.append({
            'id': row.id,
            'time': row.time.strftime("%d.%m.%Y %H:%M:%S"),
            'user': row.user,
            'restaurant': row.restaurant,
            'checklist': row.checklist,
            'question': row.question,
            'answer': int(row.mark) if row.mark in [0, 1] else None
        })

    return jsonify(output)


@results_bp.route('/api/results/add', methods=['POST'])
def add_result():
    data = request.json
    try:
        result = Results(
            manager=data['manager'],
            user=data['user'],
            restaurant=data['restaurant'],
            checklist=data['checklist'],
            question=data['question'],
            mark=data['mark'],
            attempt=data['attempt']
        )
        db.session.add(result)
        db.session.commit()
        return jsonify({'message': 'Result added successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@results_bp.route('/api/results/update', methods=['POST'])
def update_results():
    updates = request.get_json()
    if not isinstance(updates, list):
        return jsonify({'msg': 'Неверный формат'}), 400

    for item in updates:
        result = Results.query.get(item['id'])
        if result and 'mark' in item:
            result.mark = item['mark']

    db.session.commit()
    return jsonify({'msg': 'Обновлено'}), 200


@results_bp.route('/api/results/delete', methods=['POST'])
def delete_results():
    ids = request.get_json()
    if not isinstance(ids, list):
        return jsonify({'msg': 'Неверный формат'}), 400

    for result_id in ids:
        result = Results.query.get(result_id)
        if result:
            db.session.delete(result)

    db.session.commit()
    return jsonify({'msg': 'Удалено'}), 200


@results_bp.route('/api/results/new_attempt', methods=['POST'])
def new_attempt():
    try:
        attempt = Attempts()
        db.session.add(attempt)
        db.session.commit()
        return jsonify({'id': attempt.id}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def generate_excel(query_data, columns):
    df = pd.DataFrame(query_data, columns=columns)

    output = BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name='Results')
        worksheet = writer.sheets['Results']

        for i, column in enumerate(df.columns):
            max_len = max(df[column].astype(str).map(len).max(), len(column))
            worksheet.set_column(i, i, max_len + 2)

    output.seek(0)
    return output


@results_bp.route('/api/results/full', methods=['GET'])
def export_full_results():
    date_start = request.args.get('date_start')
    date_end = request.args.get('date_end')

    Manager = db.aliased(Users)

    correct_sum_expr = func.sum(
        case(
            (Results.mark == 1, Questions.max_value),
            else_=0
        )
    )
    total_sum_expr = func.sum(Questions.max_value)
    score_percentage_expr = func.round((correct_sum_expr * 100.0) / total_sum_expr, 2)

    max_time_expr = func.max(Results.time).label("max_time")
    start_time_expr = Attempts.time.label("start_time")

    query = (
        db.session.query(
            Users.russian_name.label("Пользователь"),
            Manager.russian_name.label("Менеджер"),
            Restaurants.name.label("Ресторан"),
            Checklists.checklist_name.label("Чеклист"),
            score_percentage_expr.label("Оценка, %"),
            start_time_expr,
            max_time_expr
        )
        .join(Users, Results.user == Users.id)
        .join(Manager, Results.manager == Manager.id)
        .join(Restaurants, Results.restaurant == Restaurants.id)
        .join(Checklists, Results.checklist == Checklists.id)
        .join(Questions, Results.question == Questions.id)
        .join(Attempts, Results.attempt == Attempts.id)
    )

    if date_start and date_end and date_start == date_end:
        query = query.filter(func.date(Attempts.time) == date_start)
    else:
        query = query.filter(Attempts.time.between(f"{date_start} 00:00:00", f"{date_end} 23:59:59"))

    query = query.group_by(
        Users.russian_name,
        Manager.russian_name,
        Restaurants.name,
        Checklists.checklist_name,
        Attempts.time
    )

    result_data = query.all()

    formatted_data = []
    for row in result_data:
        start = row.start_time.strftime('%d.%m.%Y %H:%M')
        end = row.max_time.strftime('%H:%M')
        formatted_datetime = f"{start} - {end}"
        formatted_data.append((
            row.Пользователь,
            row.Менеджер,
            formatted_datetime,
            row.Ресторан,
            row.Чеклист,
            row._asdict().get("Оценка, %")
        ))

    excel_file = generate_excel(
        formatted_data,
        ["Пользователь", "Менеджер", "Дата и время", "Ресторан", "Чеклист", "Оценка, %"]
    )

    return send_file(
        excel_file,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name="full_results.xlsx"
    )


@results_bp.route('/api/results/filtered', methods=['POST'])
def export_filtered_results():
    data = request.get_json()

    date_start = data.get('date_start')
    date_end = data.get('date_end')
    user_ids = data.get('users', [])
    restaurant_ids = data.get('restaurants', [])
    checklist_ids = data.get('checklists', [])

    Manager = db.aliased(Users)

    correct_sum_expr = func.sum(
        case(
            (Results.mark == 1, Questions.max_value),
            else_=0
        )
    )
    total_sum_expr = func.sum(Questions.max_value)
    score_percentage_expr = func.round((correct_sum_expr * 100.0) / total_sum_expr, 2)

    subquery_last_time = (
        db.session.query(
            Results.attempt.label("attempt_id"),
            func.max(Results.time).label("end_time")
        )
        .group_by(Results.attempt)
        .subquery()
    )

    query = (
        db.session.query(
            Users.russian_name.label("Пользователь"),
            Manager.russian_name.label("Менеджер"),
            func.concat(
                func.date_format(Attempts.time, '%d.%m.%Y'),
                ' ',
                func.date_format(Attempts.time, '%H:%i'),
                ' - ',
                func.date_format(subquery_last_time.c.end_time, '%H:%i')
            ).label("Дата и время"),
            Restaurants.name.label("Ресторан"),
            Checklists.checklist_name.label("Чеклист"),
            score_percentage_expr.label("Оценка, %")
        )
        .select_from(Results)
        .join(Users, Results.user == Users.id)
        .join(Manager, Results.manager == Manager.id)
        .join(Restaurants, Results.restaurant == Restaurants.id)
        .join(Checklists, Results.checklist == Checklists.id)
        .join(Questions, Results.question == Questions.id)
        .join(Attempts, Results.attempt == Attempts.id)
        .join(subquery_last_time, Results.attempt == subquery_last_time.c.attempt_id)
    )

    if date_start and date_end:
        query = query.filter(Attempts.time.between(f"{date_start} 00:00:00", f"{date_end} 23:59:59"))

    if user_ids:
        query = query.filter(Results.user.in_(user_ids))

    if restaurant_ids:
        query = query.filter(Results.restaurant.in_(restaurant_ids))

    if checklist_ids:
        query = query.filter(Results.checklist.in_(checklist_ids))

    query = query.group_by(
        Results.attempt,
        Users.russian_name,
        Manager.russian_name,
        Attempts.time,
        subquery_last_time.c.end_time,
        Restaurants.name,
        Checklists.checklist_name
    )

    result_data = query.all()

    excel_file = generate_excel(result_data, ["Пользователь", "Менеджер", "Дата и время", "Ресторан", "Чеклист", "Оценка, %"])

    return send_file(
        excel_file,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name="filtered_results.xlsx"
    )


@results_bp.route('/api/results/graph', methods=['POST'])
def get_histogram_data():
    data = request.get_json()

    date_start = data.get('date_start')
    date_end = data.get('date_end')
    user = data.get('user')
    restaurant = data.get('restaurant')
    checklist = data.get('checklist')

    if not all([date_start, date_end, user, restaurant, checklist]):
        return jsonify({'error': 'Все поля обязательны'}), 400

    try:
        date_start_obj = datetime.strptime(date_start, '%Y-%m-%d')
        date_end_obj = datetime.strptime(date_end, '%Y-%m-%d')
    except ValueError:
        return jsonify({'error': 'Неверный формат даты'}), 400

    correct_sum_expr = func.sum(
        case(
            (Results.mark == 1, cast(Questions.max_value, db.Float)),
            else_=0
        )
    )

    total_sum_expr = func.sum(cast(Questions.max_value, db.Float))

    score_percentage_expr = func.round((correct_sum_expr * 100.0) / total_sum_expr, 2)

    query = (
        db.session.query(
            cast(Results.time, Date).label('date'),
            correct_sum_expr.label('score'),
            score_percentage_expr.label('percent')
        )
        .join(Questions, Results.question == Questions.id)
        .join(Attempts, Results.attempt == Attempts.id)
        .filter(Attempts.time.between(f"{date_start} 00:00:00", f"{date_end} 23:59:59"))
        .filter(Results.user == str(user))
        .filter(Results.restaurant == str(restaurant))
        .filter(Results.checklist == str(checklist))
        .group_by(cast(Results.time, Date))
        .order_by(cast(Results.time, Date).asc())
    )

    result = query.all()

    output = [{
        "date": row.date.strftime('%d.%m.%Y'),
        "score": float(row.score),
        "percent": float(row.percent)
    } for row in result]

    return jsonify({"data": output})

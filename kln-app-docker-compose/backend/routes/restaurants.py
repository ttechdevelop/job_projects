from flask import Blueprint, request, jsonify
from models import db, Restaurants


restaurants_bp = Blueprint('restaurants', __name__)

@restaurants_bp.route('/api/restaurants', methods=['GET'])
def get_restaurants():
    restaurants = Restaurants.query.order_by(Restaurants.id).all()
    return jsonify([{'id': r.id, 'name': r.name} for r in restaurants])


@restaurants_bp.route('/api/restaurants/add', methods=['POST'])
def add_restaurant():
    data = request.get_json()
    name = data.get('name', '').strip()
    if not name:
        return jsonify({'msg': 'Название не может быть пустым'}), 400

    existing = Restaurants.query.filter(Restaurants.name == name).first()
    if existing:
        return jsonify({'msg': 'Ресторан с таким названием уже существует'}), 400

    new_rest = Restaurants(name=name, status=1)
    db.session.add(new_rest)
    db.session.commit()
    return jsonify({'msg': 'Ресторан добавлен'}), 200


@restaurants_bp.route('/api/restaurants/update', methods=['POST'])
def update_restaurants():
    data = request.get_json()

    for item in data:
        rest = Restaurants.query.get(item['id'])
        if not rest:
            continue

        new_name = item.get('name', '').strip()
        if new_name != rest.name:
            exists = Restaurants.query.filter(Restaurants.name == new_name, Restaurants.id != rest.id).first()
            if exists:
                return jsonify({'msg': f'Название "{new_name}" уже используется'}), 400

        rest.name = new_name

    db.session.commit()
    return jsonify({'msg': 'Обновлено'}), 200


@restaurants_bp.route('/api/restaurants/delete', methods=['POST'])
def delete_restaurants():
    ids = request.get_json()
    if not isinstance(ids, list):
        return jsonify({'msg': 'Ожидается список id'}), 400
    for rid in ids:
        rest = Restaurants.query.get(rid)
        if rest:
            db.session.delete(rest)
    db.session.commit()
    return jsonify({'msg': 'Удалено'}), 200

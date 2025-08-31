from flask import Blueprint, request, jsonify
from models import db, Access, Users, Restaurants
from sqlalchemy import case


access_bp = Blueprint('access', __name__)

ROLES = {
    'manager': '3',
    'waiter': '1'
}

@access_bp.route('/api/access/<role>', methods=['GET'])
def get_access(role):
    role_id = ROLES.get(role)
    if not role_id:
        return jsonify({'msg': 'Роль не найдена'}), 400

    all_users = {
        str(u.id): u.russian_name
        for u in Users.query.filter_by(role=role_id, status=1).all()
    }

    all_restaurants = {
        str(r.id): r.name
        for r in Restaurants.query.all()
    }

    result = []
    for entry in Access.query.all():
        user_name = all_users.get(entry.user)
        restaurant_name = all_restaurants.get(entry.restaurant)
        if user_name and restaurant_name:
            result.append({
                'id': entry.id,
                'user': user_name,
                'restaurant': restaurant_name
            })

    return jsonify(result)


@access_bp.route('/api/access/add', methods=['POST'])
def add_access():
    data = request.get_json()
    if not isinstance(data, list):
        return jsonify({'msg': 'Неверный формат, нужен список'}), 400

    added = []
    skipped = []

    users = {str(u.id): u.russian_name for u in Users.query.all()}
    restaurants = {str(r.id): r.name for r in Restaurants.query.all()}

    for item in data:
        user_id = str(item.get('user_id'))
        restaurant_id = str(item.get('restaurant_id'))

        if not user_id or not restaurant_id:
            skipped.append({'user': users.get(user_id, user_id), 'restaurant': restaurants.get(restaurant_id, restaurant_id)})
            continue

        exists = Access.query.filter_by(user=user_id, restaurant=restaurant_id).first()
        if exists:
            skipped.append({'user': users.get(user_id, user_id), 'restaurant': restaurants.get(restaurant_id, restaurant_id)})
            continue

        db.session.add(Access(user=user_id, restaurant=restaurant_id))
        added.append({'user': users.get(user_id, user_id), 'restaurant': restaurants.get(restaurant_id, restaurant_id)})

    db.session.commit()

    return jsonify({
        'msg': 'Добавление завершено',
        'added': added,
        'skipped': skipped
    })


@access_bp.route('/api/access/update', methods=['POST'])
def update_access():
    data = request.get_json()
    if not isinstance(data, list):
        return jsonify({'msg': 'Неверный формат'}), 400

    for entry in data:
        access = Access.query.get(entry['id'])
        if not access:
            continue

        new_rest_id = str(entry['restaurant']).strip()

        duplicate = Access.query.filter(
            Access.user == access.user,
            Access.restaurant == new_rest_id,
            Access.id != access.id
        ).first()

        if duplicate:
            return jsonify({'msg': f'Некоторые пользователи уже привязаны к ресторану'}), 400

        access.restaurant = new_rest_id

    db.session.commit()
    return jsonify({'msg': 'Обновлено'}), 200


@access_bp.route('/api/access/delete', methods=['POST'])
def delete_access():
    ids = request.get_json()

    if not isinstance(ids, list):
        return jsonify({'msg': 'Неверный формат'}), 400

    for access_id in ids:
        access = Access.query.get(access_id)
        if access:
            db.session.delete(access)

    db.session.commit()
    return jsonify({'msg': 'Удалено'}), 200


@access_bp.route('/api/users')
def get_users():
    role = request.args.get('role')
    query = Users.query.filter_by(status=1)

    if role in ROLES:
        query = query.filter_by(role=ROLES[role])

    return jsonify([
        {'id': u.id, 'russian_name': u.russian_name}
        for u in query.order_by(Users.russian_name).all()
    ])


@access_bp.route('/api/users_with_restaurants', methods=['GET'])
def get_users_with_restaurant():
    role = request.args.get('role')
    if role not in ROLES:
        return jsonify({'msg': 'Недопустимая роль'}), 400

    role_id = ROLES[role]
    users = Users.query.filter_by(role=role_id, status=1).order_by(Users.russian_name).all()
    accesses = Access.query.all()
    restaurants_dict = {str(r.id).strip(): r.name for r in Restaurants.query.all()}

    user_restaurants = {}
    for a in accesses:
        uid = str(a.user).strip()
        rid = str(a.restaurant).strip()

        if uid and rid in restaurants_dict:
            user_restaurants.setdefault(uid, set()).add(restaurants_dict[rid])

    result = []
    for u in users:
        uid_str = str(u.id)
        if uid_str in user_restaurants:
            for rest in sorted(user_restaurants[uid_str]):
                result.append({
                    'id': u.id,
                    'russian_name': u.russian_name,
                    'restaurant_name': rest
                })

    return jsonify(result)

@access_bp.route('/api/users/<int:user_id>/restaurants', methods=['GET'])
def get_user_restaurants_by_user(user_id):
    user = Users.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    if user.role == '2': 
        restaurants = Restaurants.query.filter_by(status=1).all()
    else:
        restaurants = (
            db.session.query(Restaurants)
            .join(Access, Restaurants.id == Access.restaurant)
            .filter(Access.user == user_id, Restaurants.status == 1)
            .all()
        )

    return jsonify([
        {
            'id': r.id,
            'name': r.name,
            'status': r.status
        }
        for r in restaurants
    ])


@access_bp.route('/api/waiters/by_restaurant/<int:rest_id>', methods=['GET'])
def get_waiters_by_restaurant(rest_id):
    waiters = (
        db.session.query(Users)
        .join(Access, Access.user == Users.id)
        .filter(Access.restaurant == rest_id, Users.role == '1', Users.status == 1)
        .all()
    )
    return jsonify([
        {
            'id': w.id,
            'name': w.name,
            'russian_name': w.russian_name,
            'telegram': w.telegram,
            'password': w.password,
            'role': str(w.role),
            'status': w.status
        }
        for w in waiters
    ])

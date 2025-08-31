import bcrypt
from flask import Blueprint, request, jsonify
from models import db, Users, Roles


users_bp = Blueprint('users', __name__)

@users_bp.route('/api/users/full', methods=['GET'])
def get_full_users():
    users = Users.query.filter_by(status=1).order_by(Users.id).all()
    return jsonify([
        {
            'id': u.id,
            'name': u.name or '',
            'russian_name': u.russian_name or '',
            'telegram': u.telegram or '',
            'role': str(u.role) if u.role else ''
        }
        for u in users
    ])


@users_bp.route('/api/users/add', methods=['POST'])
def add_user():
    data = request.get_json()
    name = data.get('name', '').strip()
    russian_name = data.get('russian_name', '').strip()
    role = str(data.get('role')).strip()
    telegram = data.get('telegram', '').strip()

    if not name or not russian_name or not role:
        return jsonify({'msg': 'Недостаточно данных'}), 400

    existing_user = db.session.query(Users).filter_by(name=name).first()
    if existing_user:
        return jsonify({'msg': 'Пользователь с таким логином уже существует'}), 400

    if role == '1':
        password = bcrypt.hashpw(b'', bcrypt.gensalt()).decode('utf-8')
    else:
        raw_password = data.get('password', '').strip()
        if not raw_password:
            return jsonify({'msg': 'Пароль обязателен для этой роли'}), 400
        password = bcrypt.hashpw(raw_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    user = Users(
        name=name,
        russian_name=russian_name,
        telegram=telegram,
        password=password,
        role=role
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({'msg': 'Пользователь добавлен'}), 200


@users_bp.route('/api/users/update', methods=['POST'])
def update_users():
    data = request.get_json()

    for entry in data:
        user = Users.query.get(entry['id'])
        if not user:
            continue

        new_name = entry['name'].strip()
        if new_name != user.name:
            exists = Users.query.filter(Users.name == new_name, Users.id != user.id).first()
            if exists:
                return jsonify({'msg': f'Логин "{new_name}" уже занят другим пользователем'}), 400

        user.name = new_name
        user.russian_name = entry['russian_name'].strip()
        user.telegram = entry.get('telegram', '').strip()
        user.role = str(entry['role']).strip()

    db.session.commit()
    return jsonify({'msg': 'Обновлено'}), 200


@users_bp.route('/api/users/delete', methods=['POST'])
def delete_users():
    ids = request.get_json()
    for user_id in ids:
        user = Users.query.get(user_id)
        if user:
            db.session.delete(user)
    db.session.commit()
    return jsonify({'msg': 'Удалено'}), 200


@users_bp.route('/api/roles', methods=['GET'])
def get_roles():
    roles = Roles.query.all()
    return jsonify([
        {'id': str(r.id), 'role': r.role} 
        for r in roles
    ])


@users_bp.route('/api/users/password', methods=['POST'])
def change_password():
    data = request.get_json()
    user_id = data.get('user_id')
    new_password = data.get('new_password', '').strip()

    if not user_id or not new_password:
        return jsonify({'msg': 'Не указан пользователь или пароль'}), 400

    user = Users.query.get(user_id)
    if not user:
        return jsonify({'msg': 'Пользователь не найден'}), 404

    hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    user.password = hashed_password

    db.session.commit()
    return jsonify({'msg': 'Пароль успешно изменён'}), 200


@users_bp.route('/api/users/by_telegram/<int:telegram_id>', methods=['GET'])
def get_user_by_telegram(telegram_id):
    user = Users.query.filter_by(telegram=telegram_id, status=1).first()
    if user:
        return jsonify({
            'id': user.id,
            'name': user.name,
            'russian_name': user.russian_name,
            'telegram': user.telegram,
            'password': user.password,
            'role': str(user.role),
            'status': user.status
        })
    else:
        return jsonify({'error': f'No user found with telegram ID {telegram_id}'}), 404
    

@users_bp.route('/api/users/<int:user_id>', methods=['GET'])
def get_user_by_id(user_id):
    user = Users.query.filter_by(id=user_id, status=1).first()
    if user:
        return jsonify({
            'id': user.id,
            'name': user.name,
            'russian_name': user.russian_name,
            'telegram': user.telegram,
            'password': user.password,
            'role': str(user.role),
            'status': user.status
        })
    else:
        return jsonify({'error': f'No user found with ID {user_id}'}), 404
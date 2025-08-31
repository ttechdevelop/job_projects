from flask import Blueprint, jsonify, request
from models import db, Questions, Polls


questions_bp = Blueprint('questions', __name__)

@questions_bp.route('/api/questions', methods=['GET'])
def get_questions():
    questions = Questions.query.order_by(Questions.id).filter_by(status=1).all()
    data = [
        {
            'id': q.id,
            'text': q.question_text,
            'max_value': q.max_value
        }
        for q in questions
    ]
    return jsonify(data)


@questions_bp.route('/api/questions/add', methods=['POST'])
def add_question():
    data = request.get_json()
    text = data.get('text', '').strip()
    max_value = data.get('max_value')

    if not text or not max_value:
        return jsonify({'error': 'Поля обязательны'}), 400

    new_q = Questions(question_text=text, max_value=max_value)
    db.session.add(new_q)
    db.session.commit()

    return jsonify({'message': 'Вопрос добавлен'}), 201


@questions_bp.route('/api/questions/update', methods=['POST'])
def update_questions():
    data = request.get_json()
    for item in data:
        q = Questions.query.get(item['id'])
        if q:
            q.question_text = item['text']
            q.max_value = item['max_value']
    db.session.commit()
    return jsonify({'message': 'Вопросы обновлены'})


@questions_bp.route('/api/questions/delete', methods=['POST'])
def delete_questions():
    ids = request.get_json()
    if not isinstance(ids, list):
        return jsonify({'error': 'Неверный формат данных'}), 400

    Questions.query.filter(Questions.id.in_(ids)).delete(synchronize_session=False)
    db.session.commit()
    return jsonify({'message': 'Вопросы удалены'})


@questions_bp.route('/api/questions/by_checklist/<int:checklist_id>', methods=['GET'])
def get_questions_by_checklist(checklist_id):
    questions = (
        db.session.query(Questions)
        .join(Polls, Polls.question == Questions.id)
        .filter(Polls.checklist == checklist_id, Questions.status == 1)
        .all()
    )
    return jsonify([
        {
            'id': q.id,
            'text': q.question_text,
            'max_value': q.max_value,
            'status': q.status
        } for q in questions
    ])

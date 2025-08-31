from flask import Blueprint, request, jsonify
from models import db, Polls, Checklists, Questions


polls_bp = Blueprint('polls', __name__)

@polls_bp.route('/api/polls', methods=['GET'])
def get_polls():
    checklists = {str(c.id): c.checklist_name for c in Checklists.query.all()}
    questions = {str(q.id): q.question_text for q in Questions.query.all()}

    polls = Polls.query.all()
    result = []
    for p in polls:
        checklist_name = checklists.get(p.checklist)
        question_text = questions.get(p.question)
        if checklist_name and question_text:
            result.append({
                'id': p.id,
                'checklist_name': checklist_name,
                'question_text': question_text
            })
    return jsonify(result)


@polls_bp.route('/api/polls/add', methods=['POST'])
def add_polls():
    data = request.get_json()
    checklist_id = str(data.get('checklist_id'))
    question_ids = data.get('question_ids', [])

    if not checklist_id or not isinstance(question_ids, list):
        return jsonify({'msg': 'Некорректные данные'}), 400

    added = []
    skipped = []

    for qid in question_ids:
        qid_str = str(qid)
        exists = Polls.query.filter_by(checklist=checklist_id, question=qid_str).first()
        if exists:
            skipped.append(qid)
            continue
        db.session.add(Polls(checklist=checklist_id, question=qid_str))
        added.append(qid)

    db.session.commit()

    return jsonify({'msg': 'Добавление завершено', 'added': added, 'skipped': skipped})


@polls_bp.route('/api/polls/delete', methods=['POST'])
def delete_polls():
    ids = request.get_json()
    if not isinstance(ids, list):
        return jsonify({'msg': 'Ожидается список id'}), 400
    for pid in ids:
        poll = Polls.query.get(pid)
        if poll:
            db.session.delete(poll)
    db.session.commit()
    return jsonify({'msg': 'Удалено'}), 200


@polls_bp.route('/api/checklists', methods=['GET'])
def get_checklists():
    return jsonify([{'id': c.id, 'checklist_name': c.checklist_name} for c in Checklists.query.all()])


@polls_bp.route('/api/questions', methods=['GET'])
def get_questions():
    return jsonify([{'id': q.id, 'question_text': q.question_text} for q in Questions.query.all() ])

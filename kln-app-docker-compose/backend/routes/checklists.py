from flask import Blueprint, request, jsonify
from models import db, Checklists


checklists_bp = Blueprint('checklists', __name__)

@checklists_bp.route('/api/checklists', methods=['GET'])
def get_checklists():
    checklists = Checklists.query.filter_by(status=1).all()
    return jsonify([{'id': checklist.id, 'checklist_name': checklist.checklist_name, 'status': checklist.status} for checklist in checklists])


@checklists_bp.route('/api/checklists/add', methods=['POST'])
def add_checklist():
    name = request.json.get('name', '').strip()
    if not name:
        return jsonify({'status': 'error', 'message': 'Название чеклиста не указано'}), 400

    existing = Checklists.query.filter_by(checklist_name=name).first()
    if existing:
        return jsonify({'status': 'error', 'message': 'Такой чеклист уже существует'}), 400

    new_checklist = Checklists(checklist_name=name)
    db.session.add(new_checklist)
    db.session.commit()
    return jsonify({'status': 'success', 'id': new_checklist.id})
 

@checklists_bp.route('/api/checklists/update', methods=['POST'])
def update_checklists():
    updated_checklists = request.json
    errors = []

    for item in updated_checklists:
        checklist = Checklists.query.get(item['id'])
        if checklist:
            new_name = item.get('checklist_name', '').strip()
            if not new_name:
                errors.append(f"Чеклист с ID {item['id']}: пустое имя")
                continue

            duplicate = Checklists.query.filter(
                Checklists.checklist_name == new_name,
                Checklists.id != checklist.id
            ).first()
            if duplicate:
                errors.append(f"Чеклист уже существующий — '{new_name}'")
                continue

            checklist.checklist_name = new_name

    db.session.commit()
    if errors:
        return jsonify({'status': 'partial', 'errors': errors}), 400

    return jsonify({'status': 'success'})


@checklists_bp.route('/api/checklists/delete', methods=['POST'])
def delete_checklists():
    checklist_ids = request.json
    for checklist_id in checklist_ids:
        checklist = Checklists.query.get(checklist_id)
        if checklist:
            db.session.delete(checklist)
    db.session.commit()
    return jsonify({'status': 'success'})

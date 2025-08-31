import configparser
from flask import Flask, request, session, jsonify
from flask_cors import CORS
from models import db, Users
from routes.access import access_bp
from routes.restaurants import restaurants_bp
from routes.questions import questions_bp
from routes.checklists import checklists_bp
from routes.polls import polls_bp
from routes.users import users_bp
from routes.results import results_bp
from routes.reports import reports_bp
from flask_migrate import Migrate
import bcrypt


config = configparser.ConfigParser()
config.read('../config.ini')
db_config = config['DB']

db_user = db_config.get('user')
db_password = db_config.get('password')
db_host = db_config.get('address')
db_port = db_config.get('port')
db_name = db_config.get('database')

DATABASE_URI = f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}" 

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = '123'

db.init_app(app)
migrate = Migrate(app, db)
CORS(app, supports_credentials=True)

app.register_blueprint(access_bp)
app.register_blueprint(restaurants_bp)
app.register_blueprint(questions_bp)
app.register_blueprint(checklists_bp)
app.register_blueprint(polls_bp)
app.register_blueprint(users_bp)
app.register_blueprint(results_bp)
app.register_blueprint(reports_bp)

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = Users.query.filter_by(name=username, status=1).first()

    if user and bcrypt.checkpw(password.encode(), user.password.encode()):
        if user.role not in ['2', '3']:
            return jsonify({'msg': 'Доступ запрещён для этой роли'}), 403

        session['admin'] = user.name
        return jsonify({'msg': 'ok'})
    else:
        return jsonify({'msg': 'Неверный логин или пароль'}), 401
    

@app.route('/api/user', methods=['GET'])
def get_user():
    if 'admin' in session:
        user = Users.query.filter_by(name=session['admin']).first()
        if user:
            return jsonify({
                'russian_name': user.russian_name,
                'role': user.role 
            })
    return jsonify({'msg': 'Unauthorized'}), 401


@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear() 
    return jsonify({'msg': 'Выход выполнен'}), 200


if __name__ == 'main':
    app.run(host='0.0.0.0', port=5000)
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text


db = SQLAlchemy()

class Access(db.Model):
    __tablename__ = 'access'

    id = db.Column(db.Integer, primary_key=True)
    user = db.Column(db.Text)
    restaurant = db.Column(db.Text)


class Attempts(db.Model):
    __tablename__ = 'attempts'

    id = db.Column(db.Integer, primary_key=True)
    time = db.Column(db.TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))


class Checklists(db.Model):
    __tablename__ = 'checklists'

    id = db.Column(db.Integer, primary_key=True)
    checklist_name = db.Column(db.Text)
    status = db.Column(db.Integer, server_default=text("'1'"))


class Polls(db.Model):
    __tablename__ = 'polls'

    id = db.Column(db.Integer, primary_key=True)
    checklist = db.Column(db.Text)
    question = db.Column(db.Text)


class Questions(db.Model):
    __tablename__ = 'questions'

    id = db.Column(db.Integer, primary_key=True)
    question_text = db.Column('text', db.Text)
    max_value = db.Column(db.Text)
    status = db.Column(db.Integer, server_default=text("'1'"))


class Restaurants(db.Model):
    __tablename__ = 'restaurants'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.Text)
    status = db.Column(db.Integer, server_default=text("'1'"))


class Results(db.Model):
    __tablename__ = 'results'

    id = db.Column(db.Integer, primary_key=True)
    time = db.Column(db.TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))
    user = db.Column(db.Text)
    restaurant = db.Column(db.Text)
    checklist = db.Column(db.Text)
    question = db.Column(db.Text)
    mark = db.Column(db.Integer)
    manager = db.Column(db.Text, nullable=True)
    attempt = db.Column(db.Integer, nullable=True)


class Roles(db.Model):
    __tablename__ = 'roles'

    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.Text)


class Users(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.Text)
    russian_name = db.Column(db.Text)
    telegram = db.Column(db.String(100))
    password = db.Column(db.String(100))
    role = db.Column(db.Text)
    status = db.Column(db.Integer, server_default=text("'1'"))
    
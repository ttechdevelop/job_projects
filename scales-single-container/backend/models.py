from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()

class InventoryItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.Integer, nullable = True)
    name = db.Column(db.String(255), nullable = True)
    quantity = db.Column(db.String(25), nullable = True)
    unit = db.Column(db.String(25), nullable = True)
    total = db.Column(db.String(255), nullable = True)
    storage = db.Column(db.String(25), nullable = True)
    min_stock = db.Column(db.String(25), nullable = True)


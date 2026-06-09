from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

from flask_login import UserMixin

db = SQLAlchemy()
class Devlog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    description = db.Column(db.String(200))
    auth = db.Column(db.String(50))
    obrazok = db.Column(db.String(200), default='default_product.jpg')

class Log(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    secondary_key = db.Column(db.Integer, nullable=False)
    log_name = db.Column(db.String(80), nullable=False)
    log_text = db.Column(db.String(200))
    obrazok = db.Column(db.String(200), default='default_product.jpg')

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    role = db.Column(db.String(20), default='user')  # pre neskoršiu autorizáciu

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
import os
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'family-tree-secret-key-2026')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///family_tree.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 手动处理CORS
@app.before_request
def handle_preflight():
    if request.method == 'OPTIONS':
        response = jsonify({'message': 'OK'})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', '*')
        response.headers.add('Access-Control-Allow-Methods', '*')
        return response

@app.after_request
def add_cors_headers(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', '*')
    response.headers.add('Access-Control-Allow-Methods', '*')
    return response

db = SQLAlchemy(app)

# 成员模型
class FamilyMember(db.Model):
    __tablename__ = 'family_members'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    birth_year = db.Column(db.Integer)
    death_year = db.Column(db.Integer)
    description = db.Column(db.Text)
    photo_url = db.Column(db.String(500))
    father_id = db.Column(db.Integer, db.ForeignKey('family_members.id'), nullable=True)
    mother_id = db.Column(db.Integer, db.ForeignKey('family_members.id'), nullable=True)
    spouse_id = db.Column(db.Integer, db.ForeignKey('family_members.id'), nullable=True)
    generation = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    children = db.relationship('FamilyMember', backref=db.backref('parent', remote_side=[id]), lazy='dynamic', foreign_keys=[father_id])
    mother = db.relationship('FamilyMember', remote_side=[id], uselist=False, foreign_keys=[mother_id])
    spouse = db.relationship('FamilyMember', remote_side=[spouse_id], uselist=False, foreign_keys=[spouse_id])

# 用户模型
class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

from routes import *

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)

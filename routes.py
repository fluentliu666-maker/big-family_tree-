import os
import json
import jwt
import bcrypt
from flask import Flask, request, jsonify, session
from functools import wraps
from werkzeug.utils import secure_filename
from app import app, db, FamilyMember, User
from datetime import datetime

SECRET_KEY = app.config['SECRET_KEY']
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
            current_user = User.query.filter_by(id=data['user_id']).first()
        except:
            return jsonify({'message': 'Token is invalid'}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# 登录
@app.route('/api/auth/login', methods=['POST', 'OPTIONS'])
def login():
    if request.method == 'OPTIONS':
        return jsonify({'message': 'OK'})
    
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    user = User.query.filter_by(username=username).first()
    if not user or not bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
        return jsonify({'message': 'Invalid credentials'}), 401
    
    token = jwt.encode({'user_id': user.id, 'username': user.username}, SECRET_KEY, algorithm='HS256')
    return jsonify({'token': token, 'username': user.username})

# 登出
@app.route('/api/auth/logout', methods=['POST', 'OPTIONS'])
def logout():
    if request.method == 'OPTIONS':
        return jsonify({'message': 'OK'})
    return jsonify({'message': 'Logged out'})

# 获取当前用户
@app.route('/api/auth/me', methods=['GET', 'OPTIONS'])
@token_required
def get_me(current_user):
    if request.method == 'OPTIONS':
        return jsonify({'message': 'OK'})
    return jsonify({'id': current_user.id, 'username': current_user.username})

# 获取所有成员
@app.route('/api/members', methods=['GET', 'OPTIONS'])
def get_members():
    if request.method == 'OPTIONS':
        return jsonify({'message': 'OK'})
    members = FamilyMember.query.all()
    return jsonify([{
        'id': m.id,
        'name': m.name,
        'gender': m.gender,
        'birth_year': m.birth_year,
        'death_year': m.death_year,
        'description': m.description,
        'photo_url': m.photo_url,
        'father_id': m.father_id,
        'mother_id': m.mother_id,
        'spouse_id': m.spouse_id,
        'generation': m.generation
    } for m in members])

# 获取单个成员
@app.route('/api/members/<int:id>', methods=['GET', 'OPTIONS'])
def get_member(id):
    if request.method == 'OPTIONS':
        return jsonify({'message': 'OK'})
    member = FamilyMember.query.get_or_404(id)
    return jsonify({
        'id': member.id,
        'name': member.name,
        'gender': member.gender,
        'birth_year': member.birth_year,
        'death_year': member.death_year,
        'description': member.description,
        'photo_url': member.photo_url,
        'father_id': member.father_id,
        'mother_id': member.mother_id,
        'spouse_id': member.spouse_id,
        'generation': member.generation
    })

# 添加成员
@app.route('/api/members', methods=['POST', 'OPTIONS'])
@token_required
def add_member(current_user):
    if request.method == 'OPTIONS':
        return jsonify({'message': 'OK'})
    data = request.get_json()
    member = FamilyMember(
        name=data['name'],
        gender=data['gender'],
        birth_year=data.get('birth_year'),
        death_year=data.get('death_year'),
        description=data.get('description'),
        photo_url=data.get('photo_url'),
        father_id=data.get('father_id'),
        mother_id=data.get('mother_id'),
        spouse_id=data.get('spouse_id'),
        generation=data.get('generation', 1)
    )
    db.session.add(member)
    db.session.commit()
    return jsonify({'id': member.id, 'message': 'Member added'})

# 更新成员
@app.route('/api/members/<int:id>', methods=['PUT', 'OPTIONS'])
@token_required
def update_member(current_user, id):
    if request.method == 'OPTIONS':
        return jsonify({'message': 'OK'})
    member = FamilyMember.query.get_or_404(id)
    data = request.get_json()
    
    member.name = data.get('name', member.name)
    member.gender = data.get('gender', member.gender)
    member.birth_year = data.get('birth_year', member.birth_year)
    member.death_year = data.get('death_year', member.death_year)
    member.description = data.get('description', member.description)
    member.photo_url = data.get('photo_url', member.photo_url)
    member.father_id = data.get('father_id', member.father_id)
    member.mother_id = data.get('mother_id', member.mother_id)
    member.spouse_id = data.get('spouse_id', member.spouse_id)
    member.generation = data.get('generation', member.generation)
    
    db.session.commit()
    return jsonify({'message': 'Member updated'})

# 删除成员
@app.route('/api/members/<int:id>', methods=['DELETE', 'OPTIONS'])
@token_required
def delete_member(current_user, id):
    if request.method == 'OPTIONS':
        return jsonify({'message': 'OK'})
    member = FamilyMember.query.get_or_404(id)
    db.session.delete(member)
    db.session.commit()
    return jsonify({'message': 'Member deleted'})

# 获取树形结构
@app.route('/api/members/tree', methods=['GET', 'OPTIONS'])
def get_tree():
    if request.method == 'OPTIONS':
        return jsonify({'message': 'OK'})
    members = FamilyMember.query.all()
    
    # 构建节点字典
    nodes = {m.id: {
        'id': m.id,
        'name': m.name,
        'gender': m.gender,
        'birth_year': m.birth_year,
        'death_year': m.death_year,
        'description': m.description,
        'photo_url': m.photo_url,
        'father_id': m.father_id,
        'mother_id': m.mother_id,
        'spouse_id': m.spouse_id,
        'generation': m.generation,
        'children': []
    } for m in members}
    
    # 构建树 - 以父亲为基准
    root = None
    for m in members:
        if m.father_id is None and m.mother_id is None:
            root = nodes[m.id]
        else:
            if m.father_id and m.father_id in nodes:
                nodes[m.father_id]['children'].append(nodes[m.id])
    
    if root:
        return jsonify(root)
    return jsonify({'message': 'No family tree data'})

# 上传照片
@app.route('/api/upload', methods=['POST', 'OPTIONS'])
@token_required
def upload_file(current_user):
    if request.method == 'OPTIONS':
        return jsonify({'message': 'OK'})
    if 'file' not in request.files:
        return jsonify({'message': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'message': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(f"{current_user.id}_{int(datetime.now().timestamp())}_{file.filename}")
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        return jsonify({'url': f'/api/uploads/{filename}'})
    
    return jsonify({'message': 'Invalid file type'}), 400

# 注册白名单用户（仅用于初始化）
@app.route('/api/auth/register', methods=['POST', 'OPTIONS'])
def register():
    if request.method == 'OPTIONS':
        return jsonify({'message': 'OK'})
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if User.query.filter_by(username=username).first():
        return jsonify({'message': 'User already exists'}), 400
    
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    user = User(username=username, password_hash=password_hash)
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': 'User created'})

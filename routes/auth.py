"""
用户认证路由
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models import db, User
from datetime import datetime
from routes.utils import get_current_user_id

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.get_json()
        
        # 验证必填字段
        if not data or not data.get('username') or not data.get('email') or not data.get('password'):
            return jsonify({'error': '缺少必填字段'}), 400
        
        username = data['username'].strip()
        email = data['email'].strip().lower()
        password = data['password']
        
        # 验证用户名和邮箱是否已存在
        if User.query.filter_by(username=username).first():
            return jsonify({'error': '用户名已存在'}), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({'error': '邮箱已被注册'}), 400
        
        # 创建新用户
        user = User(
            username=username,
            email=email,
            password_hash=User.hash_password(password),
            role='user',
            is_active=True
        )
        
        db.session.add(user)
        db.session.commit()
        
        # 生成token（identity 必须是字符串）
        access_token = create_access_token(identity=str(user.id))
        
        return jsonify({
            'message': '注册成功',
            'user': user.to_dict(),
            'token': access_token
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'注册失败: {str(e)}'}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'error': '请输入用户名和密码'}), 400
        
        username = data['username'].strip()
        password = data['password']
        
        # 查找用户（支持用户名或邮箱登录）
        user = User.query.filter(
            (User.username == username) | (User.email == username)
        ).first()
        
        if not user or not user.check_password(password):
            return jsonify({'error': '用户名或密码错误'}), 401
        
        if not user.is_active:
            return jsonify({'error': '账户已被禁用'}), 403
        
        # 生成token（identity 必须是字符串）
        access_token = create_access_token(identity=str(user.id))
        
        # 调试：打印 token 信息
        print(f"[DEBUG] Login successful for user: {user.username} (ID: {user.id})")
        print(f"[DEBUG] Token generated: {access_token[:30]}...")
        
        return jsonify({
            'message': '登录成功',
            'user': user.to_dict(),
            'token': access_token
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'登录失败: {str(e)}'}), 500


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """获取当前用户信息"""
    try:
        user_id = get_current_user_id()
        print(f"[DEBUG] /auth/me called, user_id from token: {user_id} (type: {type(user_id)})")
        user = User.query.get(user_id)
        
        if not user:
            print(f"[DEBUG] User not found for ID: {user_id}")
            return jsonify({'error': '用户不存在'}), 404
        
        print(f"[DEBUG] User found: {user.username}")
        return jsonify({
            'user': user.to_dict()
        }), 200
        
    except ValueError as e:
        print(f"[DEBUG] Error converting user_id to int: {str(e)}")
        return jsonify({'error': f'无效的用户ID: {str(e)}'}), 400
    except Exception as e:
        print(f"[DEBUG] Error in /auth/me: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'获取用户信息失败: {str(e)}'}), 500


@auth_bp.route('/update', methods=['PUT'])
@jwt_required()
def update_profile():
    """更新用户信息"""
    try:
        user_id = get_current_user_id()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': '用户不存在'}), 404
        
        data = request.get_json()
        
        # 更新允许的字段
        if 'email' in data:
            email = data['email'].strip().lower()
            existing_user = User.query.filter_by(email=email).first()
            if existing_user and existing_user.id != user.id:
                return jsonify({'error': '邮箱已被使用'}), 400
            user.email = email
        
        if 'phone' in data:
            user.phone = data['phone']
        
        if 'avatar' in data:
            user.avatar = data['avatar']
        
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': '更新成功',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新失败: {str(e)}'}), 500


@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """修改密码"""
    try:
        user_id = get_current_user_id()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': '用户不存在'}), 404
        
        data = request.get_json()
        
        if not data.get('old_password') or not data.get('new_password'):
            return jsonify({'error': '请输入旧密码和新密码'}), 400
        
        if not user.check_password(data['old_password']):
            return jsonify({'error': '旧密码错误'}), 400
        
        user.password_hash = User.hash_password(data['new_password'])
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({'message': '密码修改成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'修改密码失败: {str(e)}'}), 500

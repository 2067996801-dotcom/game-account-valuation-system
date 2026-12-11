"""
账号管理路由
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from routes.utils import get_current_user_id
from models import db, User, GameAccount
from predict import predict_price
from datetime import datetime
import os
import json

accounts_bp = Blueprint('accounts', __name__)


@accounts_bp.route('/', methods=['GET'])
def get_accounts():
    """获取账号列表（公开接口，无需登录）"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status', 'approved')  # 只显示已审核通过的
        search = request.args.get('search', '')
        rank = request.args.get('rank', '')
        vip_level = request.args.get('vip_level', '')
        min_price = request.args.get('min_price', type=float)
        max_price = request.args.get('max_price', type=float)
        
        # 构建查询 - 排除已售出的账号
        if status == 'approved':
            # 只显示已审核且未售出的账号（sold状态是独立的，不会出现在approved中）
            query = GameAccount.query.filter_by(status='approved')
        else:
            query = GameAccount.query.filter_by(status=status)
        
        # 搜索
        if search:
            query = query.filter(GameAccount.title.contains(search))
        
        # 筛选
        if rank:
            query = query.filter_by(rank=rank)
        if vip_level:
            query = query.filter_by(vip_level=vip_level)
        if min_price is not None:
            query = query.filter(GameAccount.price >= min_price)
        if max_price is not None:
            query = query.filter(GameAccount.price <= max_price)
        
        # 分页
        pagination = query.order_by(GameAccount.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        accounts = [acc.to_dict(include_seller=True) for acc in pagination.items]
        
        return jsonify({
            'accounts': accounts,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取账号列表失败: {str(e)}'}), 500


@accounts_bp.route('/<int:account_id>', methods=['GET'])
def get_account(account_id):
    """获取账号详情"""
    try:
        account = GameAccount.query.get(account_id)
        
        if not account:
            return jsonify({'error': '账号不存在'}), 404
        
        # 增加浏览次数
        account.view_count += 1
        db.session.commit()
        
        return jsonify({
            'account': account.to_dict(include_seller=True)
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取账号详情失败: {str(e)}'}), 500


@accounts_bp.route('/', methods=['POST'])
@jwt_required()
def create_account():
    """发布账号"""
    try:
        user_id = get_current_user_id()
        data = request.get_json()
        
        # 验证必填字段
        if not data or not data.get('title'):
            return jsonify({'error': '标题是必填字段'}), 400
        
        # 获取价格（用户输入或预测）
        price = None
        predicted_price = None
        use_predicted_price = False
        
        if data.get('use_predicted_price'):
            # 使用模型预测价格
            predicted_price = predict_price(
                title=data.get('title', ''),
                rank=data.get('rank'),
                second_auth=data.get('second_auth'),
                vip_level=data.get('vip_level'),
                skin_count=data.get('skin_count'),
                anti_addiction=data.get('anti_addiction')
            )
            if predicted_price:
                price = predicted_price
                use_predicted_price = True
            else:
                return jsonify({'error': '价格预测失败，请手动输入价格'}), 400
        else:
            # 用户手动输入价格
            if not data.get('price'):
                return jsonify({'error': '请输入价格或选择使用预测价格'}), 400
            price = float(data['price'])
            # 同时预测价格用于参考
            predicted_price = predict_price(
                title=data.get('title', ''),
                rank=data.get('rank'),
                second_auth=data.get('second_auth'),
                vip_level=data.get('vip_level'),
                skin_count=data.get('skin_count'),
                anti_addiction=data.get('anti_addiction')
            )
        
        # 创建账号记录
        account = GameAccount(
            seller_id=user_id,
            title=data['title'],
            description=data.get('description', ''),
            price=price,
            predicted_price=predicted_price,
            use_predicted_price=use_predicted_price,
            system_version=data.get('system_version'),
            account_type=data.get('account_type'),
            service_area=data.get('service_area'),
            server=data.get('server'),
            rank=data.get('rank'),
            second_auth=data.get('second_auth'),
            vip_level=data.get('vip_level'),
            skin_count=data.get('skin_count'),
            hero_count=data.get('hero_count'),
            anti_addiction=data.get('anti_addiction'),
            status='pending',  # 待审核
            extra_info=json.dumps(data.get('extra_info', {}), ensure_ascii=False) if data.get('extra_info') else None,
            images=json.dumps(data.get('images', []), ensure_ascii=False) if data.get('images') else None
        )
        
        db.session.add(account)
        db.session.commit()
        
        return jsonify({
            'message': '账号发布成功，等待审核',
            'account': account.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'发布账号失败: {str(e)}'}), 500


@accounts_bp.route('/<int:account_id>', methods=['PUT'])
@jwt_required()
def update_account(account_id):
    """更新账号信息（仅卖家或管理员）"""
    try:
        user_id = get_current_user_id()
        user = User.query.get(user_id)
        account = GameAccount.query.get(account_id)
        
        if not account:
            return jsonify({'error': '账号不存在'}), 404
        
        # 检查权限
        if account.seller_id != user_id and user.role != 'admin':
            return jsonify({'error': '无权修改此账号'}), 403
        
        # 如果账号已审核通过，修改后需要重新审核
        if account.status == 'approved':
            account.status = 'pending'
        
        data = request.get_json()
        
        # 更新字段
        if 'title' in data:
            account.title = data['title']
        if 'description' in data:
            account.description = data.get('description')
        if 'price' in data:
            account.price = float(data['price'])
        if 'system_version' in data:
            account.system_version = data['system_version']
        if 'account_type' in data:
            account.account_type = data['account_type']
        if 'service_area' in data:
            account.service_area = data['service_area']
        if 'server' in data:
            account.server = data['server']
        if 'rank' in data:
            account.rank = data['rank']
        if 'second_auth' in data:
            account.second_auth = data['second_auth']
        if 'vip_level' in data:
            account.vip_level = data['vip_level']
        if 'skin_count' in data:
            account.skin_count = data.get('skin_count')
        if 'hero_count' in data:
            account.hero_count = data.get('hero_count')
        if 'anti_addiction' in data:
            account.anti_addiction = data.get('anti_addiction')
        if 'extra_info' in data:
            account.set_extra_info(data['extra_info'])
        if 'images' in data:
            account.set_images(data['images'])
        
        account.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': '更新成功',
            'account': account.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新失败: {str(e)}'}), 500


@accounts_bp.route('/<int:account_id>', methods=['DELETE'])
@jwt_required()
def delete_account(account_id):
    """删除账号（仅卖家或管理员）"""
    try:
        user_id = get_current_user_id()
        user = User.query.get(user_id)
        account = GameAccount.query.get(account_id)
        
        if not account:
            return jsonify({'error': '账号不存在'}), 404
        
        # 检查权限
        if account.seller_id != user_id and user.role != 'admin':
            return jsonify({'error': '无权删除此账号'}), 403
        
        db.session.delete(account)
        db.session.commit()
        
        return jsonify({'message': '删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除失败: {str(e)}'}), 500


@accounts_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_accounts():
    """获取我发布的账号"""
    try:
        user_id = get_current_user_id()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status', '')
        
        query = GameAccount.query.filter_by(seller_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        pagination = query.order_by(GameAccount.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        accounts = [acc.to_dict() for acc in pagination.items]
        
        return jsonify({
            'accounts': accounts,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取账号列表失败: {str(e)}'}), 500


@accounts_bp.route('/predict', methods=['POST'])
def predict_account_price():
    """预测账号价格（无需登录）"""
    try:
        data = request.get_json()
        
        if not data or not data.get('title'):
            return jsonify({'error': '标题是必填字段'}), 400
        
        predicted_price = predict_price(
            title=data.get('title', ''),
            rank=data.get('rank'),
            second_auth=data.get('second_auth'),
            vip_level=data.get('vip_level'),
            skin_count=data.get('skin_count'),
            anti_addiction=data.get('anti_addiction')
        )
        
        if predicted_price is None:
            return jsonify({'error': '价格预测失败'}), 500
        
        # jsonify 不支持 numpy.float32 等类型，先转为 Python float
        predicted_price_value = float(predicted_price)
        return jsonify({
            'predicted_price': round(predicted_price_value, 2)
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'预测失败: {str(e)}'}), 500

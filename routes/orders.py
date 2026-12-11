"""
订单管理路由
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from routes.utils import get_current_user_id
from models import db, User, GameAccount, Order
from datetime import datetime

orders_bp = Blueprint('orders', __name__)


@orders_bp.route('/', methods=['POST'])
@jwt_required()
def create_order():
    """创建订单"""
    try:
        buyer_id = get_current_user_id()
        data = request.get_json()
        
        if not data or not data.get('account_id'):
            return jsonify({'error': '请选择要购买的账号'}), 400
        
        account_id = data['account_id']
        account = GameAccount.query.get(account_id)
        
        if not account:
            return jsonify({'error': '账号不存在'}), 404
        
        if account.status != 'approved':
            return jsonify({'error': '该账号暂不可购买'}), 400
        
        if account.seller_id == buyer_id:
            return jsonify({'error': '不能购买自己发布的账号'}), 400
        
        if account.status == 'sold':
            return jsonify({'error': '该账号已售出'}), 400
        
        # 创建订单
        order = Order(
            order_no=Order.generate_order_no(),
            buyer_id=buyer_id,
            seller_id=account.seller_id,
            account_id=account_id,
            price=account.price,
            status='pending',
            buyer_note=data.get('buyer_note', '')
        )
        
        db.session.add(order)
        # 将账号状态改为已售出
        account.status = 'sold'
        db.session.commit()
        
        return jsonify({
            'message': '订单创建成功',
            'order': order.to_dict(include_account=True, include_seller=True)
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'创建订单失败: {str(e)}'}), 500


@orders_bp.route('/', methods=['GET'])
@jwt_required()
def get_orders():
    """获取订单列表"""
    try:
        user_id = get_current_user_id()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status', '')
        role = request.args.get('role', 'buyer')  # buyer 或 seller
        
        if role == 'buyer':
            query = Order.query.filter_by(buyer_id=user_id)
        else:
            query = Order.query.filter_by(seller_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        pagination = query.order_by(Order.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        orders = [order.to_dict(include_account=True, include_buyer=(role=='seller'), include_seller=(role=='buyer')) 
                  for order in pagination.items]
        
        return jsonify({
            'orders': orders,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取订单列表失败: {str(e)}'}), 500


@orders_bp.route('/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    """获取订单详情"""
    try:
        user_id = get_current_user_id()
        order = Order.query.get(order_id)
        
        if not order:
            return jsonify({'error': '订单不存在'}), 404
        
        # 检查权限
        if order.buyer_id != user_id and order.seller_id != user_id:
            return jsonify({'error': '无权查看此订单'}), 403
        
        return jsonify({
            'order': order.to_dict(include_account=True, include_buyer=True, include_seller=True)
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取订单详情失败: {str(e)}'}), 500


@orders_bp.route('/<int:order_id>/pay', methods=['POST'])
@jwt_required()
def pay_order(order_id):
    """支付订单"""
    try:
        user_id = get_current_user_id()
        order = Order.query.get(order_id)
        
        if not order:
            return jsonify({'error': '订单不存在'}), 404
        
        if order.buyer_id != user_id:
            return jsonify({'error': '无权操作此订单'}), 403
        
        if order.status != 'pending':
            return jsonify({'error': '订单状态不正确'}), 400
        
        data = request.get_json() or {}
        
        order.status = 'paid'
        order.payment_method = data.get('payment_method', '其他')
        order.payment_time = datetime.utcnow()
        order.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': '支付成功',
            'order': order.to_dict(include_account=True)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'支付失败: {str(e)}'}), 500


@orders_bp.route('/<int:order_id>/ship', methods=['POST'])
@jwt_required()
def ship_order(order_id):
    """卖家发送账号信息"""
    try:
        user_id = get_current_user_id()
        order = Order.query.get(order_id)
        
        if not order:
            return jsonify({'error': '订单不存在'}), 404
        
        # 只有卖家可以发送
        if order.seller_id != user_id:
            return jsonify({'error': '只有卖家可以发送账号信息'}), 403
        
        if order.status != 'paid':
            return jsonify({'error': '订单状态不正确，只有已支付的订单才能发送'}), 400
        
        order.status = 'shipped'
        order.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': '账号信息已发送',
            'order': order.to_dict(include_account=True)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'发送失败: {str(e)}'}), 500


@orders_bp.route('/<int:order_id>/complete', methods=['POST'])
@jwt_required()
def complete_order(order_id):
    """买家确认完成订单"""
    try:
        user_id = get_current_user_id()
        order = Order.query.get(order_id)
        
        if not order:
            return jsonify({'error': '订单不存在'}), 404
        
        # 只有买家可以确认完成
        if order.buyer_id != user_id:
            return jsonify({'error': '只有买家可以确认完成订单'}), 403
        
        if order.status != 'shipped':
            return jsonify({'error': '订单状态不正确，请等待卖家发送账号信息'}), 400
        
        order.status = 'completed'
        order.completed_time = datetime.utcnow()
        order.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': '订单已完成',
            'order': order.to_dict(include_account=True)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'完成订单失败: {str(e)}'}), 500


@orders_bp.route('/<int:order_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_order(order_id):
    """取消订单"""
    try:
        user_id = get_current_user_id()
        order = Order.query.get(order_id)
        
        if not order:
            return jsonify({'error': '订单不存在'}), 404
        
        # 只有买家可以取消订单
        if order.buyer_id != user_id:
            return jsonify({'error': '无权操作此订单'}), 403
        
        if order.status not in ['pending', 'paid', 'shipped']:
            return jsonify({'error': '订单状态不正确，无法取消'}), 400
        
        # 恢复账号状态
        account = order.account
        if account:
            account.status = 'approved'
        
        order.status = 'cancelled'
        order.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': '订单已取消',
            'order': order.to_dict(include_account=True)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'取消订单失败: {str(e)}'}), 500


@orders_bp.route('/<int:order_id>/rate', methods=['POST'])
@jwt_required()
def rate_order(order_id):
    """评价订单"""
    try:
        user_id = get_current_user_id()
        order = Order.query.get(order_id)
        
        if not order:
            return jsonify({'error': '订单不存在'}), 404
        
        data = request.get_json()
        if not data or not data.get('rating'):
            return jsonify({'error': '请提供评分'}), 400
        
        rating = int(data['rating'])
        if rating < 1 or rating > 5:
            return jsonify({'error': '评分必须在1-5之间'}), 400
        
        if order.buyer_id == user_id:
            order.buyer_rating = rating
            order.buyer_comment = data.get('comment', '')
        elif order.seller_id == user_id:
            order.seller_rating = rating
            order.seller_comment = data.get('comment', '')
        else:
            return jsonify({'error': '无权评价此订单'}), 403
        
        order.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': '评价成功',
            'order': order.to_dict(include_account=True)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'评价失败: {str(e)}'}), 500

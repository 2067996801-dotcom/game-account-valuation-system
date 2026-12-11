"""
数据分析路由
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from routes.utils import get_current_user_id
from models import db, User, GameAccount
from sqlalchemy import func, extract
from datetime import datetime, timedelta
import json

analytics_bp = Blueprint('analytics', __name__)


def require_admin():
    """检查是否为管理员"""
    user_id = get_current_user_id()
    user = User.query.get(user_id)
    if not user or user.role != 'admin':
        return None
    return user


@analytics_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard():
    """获取仪表盘数据（管理员和用户都可以访问）"""
    try:
        user_id = get_current_user_id()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': '用户不存在'}), 404
        
        # 基础统计
        total_accounts = GameAccount.query.count()
        approved_accounts = GameAccount.query.filter_by(status='approved').count()
        pending_accounts = GameAccount.query.filter_by(status='pending').count()
        total_users = User.query.count()
        
        # 如果是管理员，返回全部数据；否则只返回用户自己的数据
        if user.role == 'admin':
            my_accounts = GameAccount.query.count()
            my_pending = GameAccount.query.filter_by(status='pending').count()
            my_approved = GameAccount.query.filter_by(status='approved').count()
        else:
            my_accounts = GameAccount.query.filter_by(seller_id=user_id).count()
            my_pending = GameAccount.query.filter_by(seller_id=user_id, status='pending').count()
            my_approved = GameAccount.query.filter_by(seller_id=user_id, status='approved').count()
        
        # 价格统计
        price_stats = db.session.query(
            func.avg(GameAccount.price).label('avg_price'),
            func.min(GameAccount.price).label('min_price'),
            func.max(GameAccount.price).label('max_price'),
            func.sum(GameAccount.price).label('total_price')
        ).filter_by(status='approved').first()
        
        # 处理price_stats可能为None的情况
        if price_stats:
            price_stats_dict = {
                'avg_price': round(price_stats.avg_price or 0, 2),
                'min_price': round(price_stats.min_price or 0, 2),
                'max_price': round(price_stats.max_price or 0, 2),
                'total_price': round(price_stats.total_price or 0, 2)
            }
        else:
            price_stats_dict = {
                'avg_price': 0,
                'min_price': 0,
                'max_price': 0,
                'total_price': 0
            }
        
        return jsonify({
            'total_accounts': total_accounts,
            'approved_accounts': approved_accounts,
            'pending_accounts': pending_accounts,
            'total_users': total_users,
            'my_accounts': my_accounts,
            'my_pending': my_pending,
            'my_approved': my_approved,
            'price_stats': price_stats_dict
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取仪表盘数据失败: {str(e)}'}), 500


@analytics_bp.route('/price-distribution', methods=['GET'])
@jwt_required()
def get_price_distribution():
    """获取价格分布数据（用于ECharts）"""
    try:
        user_id = get_current_user_id()
        user = User.query.get(user_id)
        
        # 查询已审核通过的账号
        query = GameAccount.query.filter_by(status='approved')
        
        # 如果不是管理员，只查询自己的账号
        if user.role != 'admin':
            query = query.filter_by(seller_id=user_id)
        
        accounts = query.all()
        
        # 价格区间分布
        ranges = [
            (0, 200, '0-200'),
            (200, 400, '200-400'),
            (400, 600, '400-600'),
            (600, 800, '600-800'),
            (800, 1000, '800-1000'),
            (1000, 1500, '1000-1500'),
            (1500, 2000, '1500-2000'),
            (2000, float('inf'), '2000+')
        ]
        
        distribution = {label: 0 for _, _, label in ranges}
        
        for account in accounts:
            price = account.price
            for min_price, max_price, label in ranges:
                if min_price <= price < max_price:
                    distribution[label] += 1
                    break
        
        # 转换为ECharts格式
        categories = list(distribution.keys())
        values = list(distribution.values())
        
        return jsonify({
            'categories': categories,
            'values': values
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取价格分布失败: {str(e)}'}), 500


@analytics_bp.route('/rank-distribution', methods=['GET'])
@jwt_required()
def get_rank_distribution():
    """获取段位分布数据"""
    try:
        user_id = get_current_user_id()
        user = User.query.get(user_id)
        
        query = GameAccount.query.filter_by(status='approved')
        
        if user.role != 'admin':
            query = query.filter_by(seller_id=user_id)
        
        # 按段位分组统计
        rank_stats = db.session.query(
            GameAccount.rank,
            func.count(GameAccount.id).label('count')
        ).filter_by(status='approved')
        
        if user.role != 'admin':
            rank_stats = rank_stats.filter_by(seller_id=user_id)
        
        rank_stats = rank_stats.group_by(GameAccount.rank).all()
        
        categories = [item[0] or '未知' for item in rank_stats]
        values = [item[1] for item in rank_stats]
        
        return jsonify({
            'categories': categories,
            'values': values
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取段位分布失败: {str(e)}'}), 500


@analytics_bp.route('/vip-distribution', methods=['GET'])
@jwt_required()
def get_vip_distribution():
    """获取贵族等级分布数据"""
    try:
        user_id = get_current_user_id()
        user = User.query.get(user_id)
        
        query = GameAccount.query.filter_by(status='approved')
        
        if user.role != 'admin':
            query = query.filter_by(seller_id=user_id)
        
        # 按贵族等级分组统计
        vip_stats = db.session.query(
            GameAccount.vip_level,
            func.count(GameAccount.id).label('count')
        ).filter_by(status='approved')
        
        if user.role != 'admin':
            vip_stats = vip_stats.filter_by(seller_id=user_id)
        
        vip_stats = vip_stats.group_by(GameAccount.vip_level).all()
        
        categories = [item[0] or '未知' for item in vip_stats]
        values = [item[1] for item in vip_stats]
        
        return jsonify({
            'categories': categories,
            'values': values
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取贵族等级分布失败: {str(e)}'}), 500


@analytics_bp.route('/time-trend', methods=['GET'])
@jwt_required()
def get_time_trend():
    """获取时间趋势数据（按日期统计账号发布数量）"""
    try:
        user_id = get_current_user_id()
        user = User.query.get(user_id)
        
        # 获取最近30天的数据
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=30)
        
        query = GameAccount.query.filter(
            GameAccount.created_at >= start_date,
            GameAccount.status == 'approved'
        )
        
        if user.role != 'admin':
            query = query.filter_by(seller_id=user_id)
        
        # 按日期分组统计
        daily_stats = db.session.query(
            func.date(GameAccount.created_at).label('date'),
            func.count(GameAccount.id).label('count')
        ).filter(
            GameAccount.created_at >= start_date,
            GameAccount.status == 'approved'
        )
        
        if user.role != 'admin':
            daily_stats = daily_stats.filter_by(seller_id=user_id)
        
        daily_stats = daily_stats.group_by(
            func.date(GameAccount.created_at)
        ).order_by('date').all()

        # SQLite 的 func.date() 常返回字符串；其他数据库可能返回 date 对象
        dates = []
        counts = []
        for date_value, count_value in daily_stats:
            if date_value is None:
                continue
            if isinstance(date_value, str):
                dates.append(date_value)
            else:
                dates.append(date_value.strftime('%Y-%m-%d'))
            counts.append(int(count_value or 0))
        
        return jsonify({
            'dates': dates,
            'counts': counts
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取时间趋势失败: {str(e)}'}), 500


@analytics_bp.route('/price-vs-features', methods=['GET'])
@jwt_required()
def get_price_vs_features():
    """获取价格与特征关系数据（皮肤数量、英雄数量等）"""
    try:
        user_id = get_current_user_id()
        user = User.query.get(user_id)
        
        query = GameAccount.query.filter_by(status='approved')
        
        if user.role != 'admin':
            query = query.filter_by(seller_id=user_id)
        
        accounts = query.filter(
            GameAccount.skin_count.isnot(None),
            GameAccount.price.isnot(None)
        ).limit(100).all()
        
        # 皮肤数量与价格的关系
        skin_data = [
            {'skin_count': acc.skin_count, 'price': acc.price}
            for acc in accounts if acc.skin_count
        ]
        
        # 贵族等级与平均价格的关系
        vip_price_stats = db.session.query(
            GameAccount.vip_level,
            func.avg(GameAccount.price).label('avg_price'),
            func.count(GameAccount.id).label('count')
        ).filter_by(status='approved')
        
        if user.role != 'admin':
            vip_price_stats = vip_price_stats.filter_by(seller_id=user_id)
        
        vip_price_stats = vip_price_stats.group_by(GameAccount.vip_level).all()
        
        vip_levels = [item[0] or '未知' for item in vip_price_stats]
        avg_prices = [round(item[1] or 0, 2) for item in vip_price_stats]
        
        return jsonify({
            'skin_data': skin_data,
            'vip_levels': vip_levels,
            'avg_prices': avg_prices
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取特征关系数据失败: {str(e)}'}), 500


@analytics_bp.route('/order-stats', methods=['GET'])
@jwt_required()
def get_order_stats():
    """获取订单统计数据"""
    try:
        from models import Order
        
        user_id = get_current_user_id()
        user = User.query.get(user_id)
        
        # 订单状态统计
        if user.role == 'admin':
            order_stats = db.session.query(
                Order.status,
                func.count(Order.id).label('count')
            ).group_by(Order.status).all()
            
            total_orders = Order.query.count()
            total_revenue = db.session.query(func.sum(Order.price)).filter_by(status='completed').scalar() or 0
        else:
            order_stats = db.session.query(
                Order.status,
                func.count(Order.id).label('count')
            ).filter(
                (Order.buyer_id == user_id) | (Order.seller_id == user_id)
            ).group_by(Order.status).all()
            
            total_orders = Order.query.filter(
                (Order.buyer_id == user_id) | (Order.seller_id == user_id)
            ).count()
            total_revenue = db.session.query(func.sum(Order.price)).filter(
                Order.status == 'completed',
                (Order.buyer_id == user_id) | (Order.seller_id == user_id)
            ).scalar() or 0
        
        status_counts = {item[0]: item[1] for item in order_stats}
        
        # 最近7天的订单趋势
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=7)
        
        if user.role == 'admin':
            daily_orders = db.session.query(
                func.date(Order.created_at).label('date'),
                func.count(Order.id).label('count')
            ).filter(
                Order.created_at >= start_date
            ).group_by(func.date(Order.created_at)).order_by('date').all()
        else:
            daily_orders = db.session.query(
                func.date(Order.created_at).label('date'),
                func.count(Order.id).label('count')
            ).filter(
                Order.created_at >= start_date,
                (Order.buyer_id == user_id) | (Order.seller_id == user_id)
            ).group_by(func.date(Order.created_at)).order_by('date').all()
        
        dates = []
        counts = []
        for date_value, count_value in daily_orders:
            if date_value:
                if isinstance(date_value, str):
                    dates.append(date_value)
                else:
                    dates.append(date_value.strftime('%Y-%m-%d'))
                counts.append(int(count_value or 0))
        
        return jsonify({
            'status_counts': status_counts,
            'total_orders': total_orders,
            'total_revenue': round(total_revenue, 2),
            'daily_orders': {
                'dates': dates,
                'counts': counts
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取订单统计失败: {str(e)}'}), 500


@analytics_bp.route('/user-stats', methods=['GET'])
@jwt_required()
def get_user_stats():
    """获取用户统计数据"""
    try:
        user_id = get_current_user_id()
        user = User.query.get(user_id)
        
        if user.role != 'admin':
            return jsonify({'error': '需要管理员权限'}), 403
        
        # 用户注册趋势（最近30天）
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=30)
        
        daily_users = db.session.query(
            func.date(User.created_at).label('date'),
            func.count(User.id).label('count')
        ).filter(
            User.created_at >= start_date
        ).group_by(func.date(User.created_at)).order_by('date').all()
        
        dates = []
        counts = []
        for date_value, count_value in daily_users:
            if date_value:
                if isinstance(date_value, str):
                    dates.append(date_value)
                else:
                    dates.append(date_value.strftime('%Y-%m-%d'))
                counts.append(int(count_value or 0))
        
        # 活跃用户（最近7天有发布账号的用户）
        active_users = db.session.query(func.count(func.distinct(GameAccount.seller_id))).filter(
            GameAccount.created_at >= (end_date - timedelta(days=7))
        ).scalar() or 0
        
        # 用户角色分布
        role_stats = db.session.query(
            User.role,
            func.count(User.id).label('count')
        ).group_by(User.role).all()
        
        role_distribution = {item[0]: item[1] for item in role_stats}
        
        return jsonify({
            'daily_users': {
                'dates': dates,
                'counts': counts
            },
            'active_users': active_users,
            'role_distribution': role_distribution
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取用户统计失败: {str(e)}'}), 500


@analytics_bp.route('/account-quality', methods=['GET'])
@jwt_required()
def get_account_quality():
    """获取账号质量分析"""
    try:
        user_id = get_current_user_id()
        user = User.query.get(user_id)
        
        query = GameAccount.query.filter_by(status='approved')
        
        if user.role != 'admin':
            query = query.filter_by(seller_id=user_id)
        
        accounts = query.all()
        
        # 皮肤数量分布
        skin_ranges = [
            (0, 50, '0-50'),
            (50, 100, '50-100'),
            (100, 200, '100-200'),
            (200, 300, '200-300'),
            (300, float('inf'), '300+')
        ]
        
        skin_distribution = {label: 0 for _, _, label in skin_ranges}
        for account in accounts:
            if account.skin_count:
                for min_val, max_val, label in skin_ranges:
                    if min_val <= account.skin_count < max_val:
                        skin_distribution[label] += 1
                        break
        
        # 英雄数量分布
        hero_ranges = [
            (0, 50, '0-50'),
            (50, 100, '50-100'),
            (100, 150, '100-150'),
            (150, float('inf'), '150+')
        ]
        
        hero_distribution = {label: 0 for _, _, label in hero_ranges}
        for account in accounts:
            if account.hero_count:
                for min_val, max_val, label in hero_ranges:
                    if min_val <= account.hero_count < max_val:
                        hero_distribution[label] += 1
                        break
        
        # 二次实名统计
        second_auth_stats = db.session.query(
            GameAccount.second_auth,
            func.count(GameAccount.id).label('count')
        ).filter_by(status='approved')
        
        if user.role != 'admin':
            second_auth_stats = second_auth_stats.filter_by(seller_id=user_id)
        
        second_auth_stats = second_auth_stats.group_by(GameAccount.second_auth).all()
        second_auth_distribution = {item[0] or '未知': item[1] for item in second_auth_stats}
        
        return jsonify({
            'skin_distribution': skin_distribution,
            'hero_distribution': hero_distribution,
            'second_auth_distribution': second_auth_distribution
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取账号质量分析失败: {str(e)}'}), 500

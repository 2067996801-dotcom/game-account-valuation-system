"""
轮播图管理路由
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from routes.utils import get_current_user_id
from models import db, User, Banner
from datetime import datetime

banners_bp = Blueprint('banners', __name__)


def require_admin():
    """检查是否为管理员"""
    user_id = get_current_user_id()
    user = User.query.get(user_id)
    if not user or user.role != 'admin':
        return None
    return user


@banners_bp.route('/', methods=['GET'])
def get_banners():
    """获取轮播图列表（公开接口）"""
    try:
        banners = Banner.query.filter_by(is_active=True).order_by(Banner.sort_order.asc(), Banner.created_at.desc()).all()
        return jsonify({
            'banners': [banner.to_dict() for banner in banners]
        }), 200
    except Exception as e:
        return jsonify({'error': f'获取轮播图失败: {str(e)}'}), 500


@banners_bp.route('/all', methods=['GET'])
@jwt_required()
def get_all_banners():
    """获取所有轮播图（管理员）"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        banners = Banner.query.order_by(Banner.sort_order.asc(), Banner.created_at.desc()).all()
        return jsonify({
            'banners': [banner.to_dict() for banner in banners]
        }), 200
    except Exception as e:
        return jsonify({'error': f'获取轮播图失败: {str(e)}'}), 500


@banners_bp.route('/', methods=['POST'])
@jwt_required()
def create_banner():
    """创建轮播图（管理员）"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        data = request.get_json()
        if not data or not data.get('image_url'):
            return jsonify({'error': '图片URL是必填字段'}), 400
        
        banner = Banner(
            title=data.get('title', ''),
            description=data.get('description', ''),
            image_url=data['image_url'],
            link_url=data.get('link_url', ''),
            sort_order=data.get('sort_order', 0),
            is_active=data.get('is_active', True)
        )
        
        db.session.add(banner)
        db.session.commit()
        
        return jsonify({
            'message': '创建成功',
            'banner': banner.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'创建失败: {str(e)}'}), 500


@banners_bp.route('/<int:banner_id>', methods=['PUT'])
@jwt_required()
def update_banner(banner_id):
    """更新轮播图（管理员）"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        banner = Banner.query.get(banner_id)
        if not banner:
            return jsonify({'error': '轮播图不存在'}), 404
        
        data = request.get_json()
        
        if 'title' in data:
            banner.title = data['title']
        if 'description' in data:
            banner.description = data['description']
        if 'image_url' in data:
            banner.image_url = data['image_url']
        if 'link_url' in data:
            banner.link_url = data.get('link_url', '')
        if 'sort_order' in data:
            banner.sort_order = data['sort_order']
        if 'is_active' in data:
            banner.is_active = data['is_active']
        
        banner.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': '更新成功',
            'banner': banner.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新失败: {str(e)}'}), 500


@banners_bp.route('/<int:banner_id>', methods=['DELETE'])
@jwt_required()
def delete_banner(banner_id):
    """删除轮播图（管理员）"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        banner = Banner.query.get(banner_id)
        if not banner:
            return jsonify({'error': '轮播图不存在'}), 404
        
        db.session.delete(banner)
        db.session.commit()
        
        return jsonify({'message': '删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除失败: {str(e)}'}), 500

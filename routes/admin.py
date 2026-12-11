"""
管理员路由
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from routes.utils import get_current_user_id
from models import db, User, GameAccount, AuditLog
from datetime import datetime

admin_bp = Blueprint('admin', __name__)


def require_admin():
    """检查是否为管理员"""
    user_id = get_current_user_id()
    user = User.query.get(user_id)
    if not user or user.role != 'admin':
        return None
    return user


@admin_bp.route('/accounts/pending', methods=['GET'])
@jwt_required()
def get_pending_accounts():
    """获取待审核账号列表"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        query = GameAccount.query.filter_by(status='pending')
        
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
        return jsonify({'error': f'获取待审核账号失败: {str(e)}'}), 500


@admin_bp.route('/accounts/<int:account_id>/approve', methods=['POST'])
@jwt_required()
def approve_account(account_id):
    """审核通过账号"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        account = GameAccount.query.get(account_id)
        if not account:
            return jsonify({'error': '账号不存在'}), 404
        
        data = request.get_json() or {}
        
        account.status = 'approved'
        account.auditor_id = admin.id
        account.audited_at = datetime.utcnow()
        account.audit_comment = data.get('comment', '')
        
        # 记录审核日志
        audit_log = AuditLog(
            account_id=account_id,
            auditor_id=admin.id,
            action='approve',
            comment=data.get('comment', '')
        )
        db.session.add(audit_log)
        db.session.commit()
        
        return jsonify({
            'message': '审核通过',
            'account': account.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'审核失败: {str(e)}'}), 500


@admin_bp.route('/accounts/<int:account_id>/reject', methods=['POST'])
@jwt_required()
def reject_account(account_id):
    """审核拒绝账号"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        account = GameAccount.query.get(account_id)
        if not account:
            return jsonify({'error': '账号不存在'}), 404
        
        data = request.get_json()
        if not data or not data.get('comment'):
            return jsonify({'error': '请填写拒绝原因'}), 400
        
        account.status = 'rejected'
        account.auditor_id = admin.id
        account.audited_at = datetime.utcnow()
        account.audit_comment = data['comment']
        
        # 记录审核日志
        audit_log = AuditLog(
            account_id=account_id,
            auditor_id=admin.id,
            action='reject',
            comment=data['comment']
        )
        db.session.add(audit_log)
        db.session.commit()
        
        return jsonify({
            'message': '已拒绝',
            'account': account.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'审核失败: {str(e)}'}), 500


@admin_bp.route('/accounts/<int:account_id>', methods=['PUT'])
@jwt_required()
def admin_update_account(account_id):
    """管理员修改账号信息"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        account = GameAccount.query.get(account_id)
        if not account:
            return jsonify({'error': '账号不存在'}), 404
        
        data = request.get_json()
        
        # 更新所有字段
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
        # 管理员修改时，如果账号已经是approved状态，保持approved，不需要重新审核
        if 'status' in data:
            account.status = data['status']
        elif account.status == 'approved':
            # 如果原来是已审核状态，修改后保持已审核状态
            account.status = 'approved'
        
        if 'extra_info' in data:
            account.set_extra_info(data['extra_info'])
        if 'images' in data:
            account.set_images(data['images'])
        
        account.updated_at = datetime.utcnow()
        
        # 记录审核日志
        audit_log = AuditLog(
            account_id=account_id,
            auditor_id=admin.id,
            action='edit',
            comment=data.get('comment', '管理员修改')
        )
        db.session.add(audit_log)
        db.session.commit()
        
        return jsonify({
            'message': '修改成功',
            'account': account.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'修改失败: {str(e)}'}), 500


@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    """获取用户列表"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        role = request.args.get('role', '')
        search = request.args.get('search', '')
        
        query = User.query
        
        if role:
            query = query.filter_by(role=role)
        if search:
            query = query.filter(
                (User.username.contains(search)) | (User.email.contains(search))
            )
        
        pagination = query.order_by(User.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        users = [user.to_dict() for user in pagination.items]
        
        return jsonify({
            'users': users,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取用户列表失败: {str(e)}'}), 500


@admin_bp.route('/users/<int:user_id>/toggle-active', methods=['PUT'])
@jwt_required()
def toggle_user_active(user_id):
    """启用/禁用用户"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': '用户不存在'}), 404
        
        if user.id == admin.id:
            return jsonify({'error': '不能禁用自己'}), 400
        
        user.is_active = not user.is_active
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': '操作成功',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'操作失败: {str(e)}'}), 500


@admin_bp.route('/accounts/<int:account_id>/toggle-status', methods=['POST'])
@jwt_required()
def toggle_account_status(account_id):
    """管理员上架/下架账号"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        account = GameAccount.query.get(account_id)
        if not account:
            return jsonify({'error': '账号不存在'}), 404
        
        data = request.get_json()
        new_status = data.get('status')
        
        if new_status not in ['approved', 'sold']:
            return jsonify({'error': '无效的状态'}), 400
        
        old_status = account.status
        account.status = new_status
        account.updated_at = datetime.utcnow()
        
        # 记录审核日志
        audit_log = AuditLog(
            account_id=account_id,
            auditor_id=admin.id,
            action='toggle_status',
            comment=f'管理员将账号状态从 {old_status} 改为 {new_status}'
        )
        db.session.add(audit_log)
        db.session.commit()
        
        return jsonify({
            'message': '状态更新成功',
            'account': account.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'状态更新失败: {str(e)}'}), 500


@admin_bp.route('/accounts/sold', methods=['GET'])
@jwt_required()
def get_sold_accounts():
    """获取已购买（已售出）的账号列表"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search = request.args.get('search', '')
        
        # 查询已售出的账号（status='sold'）
        query = GameAccount.query.filter_by(status='sold')
        
        if search:
            query = query.filter(GameAccount.title.contains(search))
        
        pagination = query.order_by(GameAccount.updated_at.desc()).paginate(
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
        return jsonify({'error': f'获取已购买账号失败: {str(e)}'}), 500


@admin_bp.route('/accounts', methods=['GET'])
@jwt_required()
def get_all_accounts():
    """管理员获取所有账号列表（支持筛选）"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status', '')
        search = request.args.get('search', '')
        
        query = GameAccount.query
        
        if status:
            query = query.filter_by(status=status)
        
        if search:
            query = query.filter(GameAccount.title.contains(search))
        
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


@admin_bp.route('/audit-logs', methods=['GET'])
@jwt_required()
def get_audit_logs():
    """获取审核日志"""
    try:
        admin = require_admin()
        if not admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        account_id = request.args.get('account_id', type=int)
        
        query = AuditLog.query
        
        if account_id:
            query = query.filter_by(account_id=account_id)
        
        pagination = query.order_by(AuditLog.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        logs = [log.to_dict() for log in pagination.items]
        
        return jsonify({
            'logs': logs,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取审核日志失败: {str(e)}'}), 500

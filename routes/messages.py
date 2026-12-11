"""
消息路由
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models import db, User, Message, GameAccount
from datetime import datetime
from routes.utils import get_current_user_id
from sqlalchemy import or_, and_

messages_bp = Blueprint('messages', __name__)


@messages_bp.route('/', methods=['GET'])
@jwt_required()
def get_messages():
    """获取消息列表

    query params:
      - box: inbox | sent | all (默认 inbox)
      - is_read: true/false（只对 inbox/all 有意义；sent 忽略）
    """
    try:
        user_id = get_current_user_id()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        is_read = request.args.get('is_read', type=bool)
        box = request.args.get('box', 'inbox')

        if box == 'sent':
            query = Message.query.filter_by(sender_id=user_id)
        elif box == 'all':
            query = Message.query.filter(or_(Message.receiver_id == user_id, Message.sender_id == user_id))
        else:
            # inbox
            query = Message.query.filter_by(receiver_id=user_id)

        # 未读筛选只对 inbox/all（收件箱侧）生效
        if is_read is not None and box != 'sent':
            query = query.filter(Message.receiver_id == user_id).filter(Message.is_read == is_read)
        
        pagination = query.order_by(Message.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        messages = [msg.to_dict() for msg in pagination.items]
        
        return jsonify({
            'messages': messages,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取消息列表失败: {str(e)}'}), 500


@messages_bp.route('/unread-count', methods=['GET'])
@jwt_required()
def get_unread_count():
    """获取未读消息数量"""
    try:
        user_id = get_current_user_id()
        count = Message.query.filter_by(receiver_id=user_id, is_read=False).count()
        
        return jsonify({'count': count}), 200
        
    except Exception as e:
        return jsonify({'error': f'获取未读消息数量失败: {str(e)}'}), 500


@messages_bp.route('/', methods=['POST'])
@jwt_required()
def send_message():
    """发送消息"""
    try:
        user_id = get_current_user_id()
        data = request.get_json()
        
        if not data or not data.get('receiver_id') or not data.get('content'):
            return jsonify({'error': '缺少必填字段'}), 400
        
        receiver_id = data['receiver_id']
        
        # 检查接收者是否存在
        receiver = User.query.get(receiver_id)
        if not receiver:
            return jsonify({'error': '接收者不存在'}), 404
        
        # 创建消息
        message = Message(
            sender_id=user_id,
            receiver_id=receiver_id,
            account_id=data.get('account_id'),
            content=data['content'],
            message_type=data.get('message_type', 'text'),
            is_read=False
        )
        
        db.session.add(message)
        db.session.commit()
        
        return jsonify({
            'message': '发送成功',
            'data': message.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'发送消息失败: {str(e)}'}), 500


@messages_bp.route('/<int:message_id>/read', methods=['PUT'])
@jwt_required()
def mark_as_read(message_id):
    """标记消息为已读"""
    try:
        user_id = get_current_user_id()
        message = Message.query.get(message_id)
        
        if not message:
            return jsonify({'error': '消息不存在'}), 404
        
        if message.receiver_id != user_id:
            return jsonify({'error': '无权操作此消息'}), 403
        
        message.is_read = True
        db.session.commit()
        
        return jsonify({'message': '标记成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'标记失败: {str(e)}'}), 500


@messages_bp.route('/read-all', methods=['PUT'])
@jwt_required()
def mark_all_as_read():
    """标记所有消息为已读"""
    try:
        user_id = get_current_user_id()
        
        Message.query.filter_by(receiver_id=user_id, is_read=False).update(
            {'is_read': True}
        )
        db.session.commit()
        
        return jsonify({'message': '全部标记为已读'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'标记失败: {str(e)}'}), 500


@messages_bp.route('/<int:message_id>', methods=['DELETE'])
@jwt_required()
def delete_message(message_id):
    """删除消息"""
    try:
        user_id = get_current_user_id()
        message = Message.query.get(message_id)
        
        if not message:
            return jsonify({'error': '消息不存在'}), 404
        
        if message.receiver_id != user_id and message.sender_id != user_id:
            return jsonify({'error': '无权删除此消息'}), 403
        
        db.session.delete(message)
        db.session.commit()
        
        return jsonify({'message': '删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除失败: {str(e)}'}), 500


@messages_bp.route('/conversations', methods=['GET'])
@jwt_required()
def get_conversations():
    """获取所有对话列表（所有聊过天的用户）"""
    try:
        user_id = get_current_user_id()
        
        # 获取所有与当前用户相关的消息
        messages = Message.query.filter(
            or_(Message.sender_id == user_id, Message.receiver_id == user_id)
        ).order_by(Message.created_at.desc()).all()
        
        # 构建对话列表
        conversations = {}
        for msg in messages:
            # 确定对话的另一方用户ID
            other_user_id = msg.receiver_id if msg.sender_id == user_id else msg.sender_id
            
            if other_user_id not in conversations:
                # 获取对方用户信息
                other_user = User.query.get(other_user_id)
                if not other_user:
                    continue
                
                conversations[other_user_id] = {
                    'user_id': other_user_id,
                    'username': other_user.username,
                    'avatar': other_user.avatar,
                    'last_message': msg.content,
                    'last_message_time': msg.created_at,
                    'last_message_time_str': msg.created_at.isoformat() if msg.created_at else None,
                    'unread_count': 0,
                    'account_id': msg.account_id
                }
            
            # 更新未读消息数量（只统计对方发给我的未读消息）
            if msg.receiver_id == user_id and not msg.is_read:
                conversations[other_user_id]['unread_count'] += 1
            
            # 更新最新消息（如果这条消息更新）
            if msg.created_at:
                last_time = conversations[other_user_id]['last_message_time']
                if not last_time or msg.created_at > last_time:
                    conversations[other_user_id]['last_message'] = msg.content
                    conversations[other_user_id]['last_message_time'] = msg.created_at
                    conversations[other_user_id]['last_message_time_str'] = msg.created_at.isoformat()
                    conversations[other_user_id]['account_id'] = msg.account_id
        
        # 转换为列表并按时间排序
        conversation_list = []
        for conv in conversations.values():
            # 只保留需要返回的字段
            conversation_list.append({
                'user_id': conv['user_id'],
                'username': conv['username'],
                'avatar': conv['avatar'],
                'last_message': conv['last_message'],
                'last_message_time': conv['last_message_time_str'],
                'unread_count': conv['unread_count'],
                'account_id': conv['account_id']
            })
        
        conversation_list.sort(key=lambda x: x['last_message_time'] or '', reverse=True)
        
        return jsonify({
            'conversations': conversation_list
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取对话列表失败: {str(e)}'}), 500


@messages_bp.route('/with/<int:other_user_id>', methods=['GET'])
@jwt_required()
def get_messages_with_user(other_user_id):
    """获取与特定用户的所有聊天记录"""
    try:
        user_id = get_current_user_id()
        
        # 获取与对方的所有消息
        messages = Message.query.filter(
            or_(
                and_(Message.sender_id == user_id, Message.receiver_id == other_user_id),
                and_(Message.sender_id == other_user_id, Message.receiver_id == user_id)
            )
        ).order_by(Message.created_at.asc()).all()
        
        # 获取对方用户信息
        other_user = User.query.get(other_user_id)
        if not other_user:
            return jsonify({'error': '用户不存在'}), 404
        
        # 标记所有未读消息为已读
        unread_messages = [msg for msg in messages if msg.receiver_id == user_id and not msg.is_read]
        if unread_messages:
            for msg in unread_messages:
                msg.is_read = True
            db.session.commit()
        
        return jsonify({
            'messages': [msg.to_dict() for msg in messages],
            'other_user': other_user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'获取聊天记录失败: {str(e)}'}), 500

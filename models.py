
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import json

# 创建db实例，将在app.py中初始化
db = SQLAlchemy()

class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user', nullable=False)  # 'user' 或 'admin'
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    avatar = db.Column(db.String(255), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    accounts = db.relationship('GameAccount', backref='seller', lazy=True, foreign_keys='GameAccount.seller_id')
    messages_sent = db.relationship('Message', backref='sender', lazy=True, foreign_keys='Message.sender_id')
    messages_received = db.relationship('Message', backref='receiver', lazy=True, foreign_keys='Message.receiver_id')
    orders_bought = db.relationship('Order', backref='buyer', lazy=True, foreign_keys='Order.buyer_id')
    orders_sold = db.relationship('Order', backref='seller', lazy=True, foreign_keys='Order.seller_id')
    
    @staticmethod
    def hash_password(password):
        """生成密码哈希"""
        return generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'avatar': self.avatar,
            'phone': self.phone,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class GameAccount(db.Model):
    """游戏账号模型"""
    __tablename__ = 'game_accounts'
    
    id = db.Column(db.Integer, primary_key=True)
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # 基本信息
    title = db.Column(db.Text, nullable=False)  # 标题
    description = db.Column(db.Text, nullable=True)  # 详细描述
    price = db.Column(db.Float, nullable=False)  # 价格
    predicted_price = db.Column(db.Float, nullable=True)  # 模型预测价格
    use_predicted_price = db.Column(db.Boolean, default=False)  # 是否使用预测价格
    
    # 账号信息
    system_version = db.Column(db.String(50), nullable=True)  # 系统版本
    account_type = db.Column(db.String(50), nullable=True)  # 账号类型（QQ/微信）
    service_area = db.Column(db.String(100), nullable=True)  # 服务区
    server = db.Column(db.String(100), nullable=True)  # 服务器
    rank = db.Column(db.String(50), nullable=True)  # 段位
    second_auth = db.Column(db.String(50), nullable=True)  # 二次实名
    vip_level = db.Column(db.String(20), nullable=True)  # 贵族等级
    skin_count = db.Column(db.Integer, nullable=True)  # 皮肤数量
    hero_count = db.Column(db.Integer, nullable=True)  # 英雄数量
    anti_addiction = db.Column(db.String(50), nullable=True)  # 防沉迷限制
    
    # 扩展信息（JSON格式存储）
    extra_info = db.Column(db.Text, nullable=True)  # 额外信息（荣耀典藏、传说皮肤等）
    
    # 状态
    status = db.Column(db.String(20), default='pending', nullable=False, index=True)  # pending, approved, rejected, sold
    audit_comment = db.Column(db.Text, nullable=True)  # 审核备注
    auditor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)  # 审核人
    audited_at = db.Column(db.DateTime, nullable=True)  # 审核时间
    
    # 图片
    images = db.Column(db.Text, nullable=True)  # JSON格式存储图片URL列表
    
    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 统计信息
    view_count = db.Column(db.Integer, default=0)  # 浏览次数
    favorite_count = db.Column(db.Integer, default=0)  # 收藏次数
    
    # 关系
    orders = db.relationship('Order', backref='account', lazy=True)
    
    def set_extra_info(self, data):
        """设置额外信息"""
        self.extra_info = json.dumps(data, ensure_ascii=False)
    
    def get_extra_info(self):
        """获取额外信息"""
        if self.extra_info:
            return json.loads(self.extra_info)
        return {}
    
    def set_images(self, urls):
        """设置图片列表"""
        self.images = json.dumps(urls, ensure_ascii=False)
    
    def get_images(self):
        """获取图片列表"""
        if self.images:
            return json.loads(self.images)
        return []
    
    def to_dict(self, include_seller=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'price': self.price,
            'predicted_price': self.predicted_price,
            'use_predicted_price': self.use_predicted_price,
            'system_version': self.system_version,
            'account_type': self.account_type,
            'service_area': self.service_area,
            'server': self.server,
            'rank': self.rank,
            'second_auth': self.second_auth,
            'vip_level': self.vip_level,
            'skin_count': self.skin_count,
            'hero_count': self.hero_count,
            'anti_addiction': self.anti_addiction,
            'extra_info': self.get_extra_info(),
            'status': self.status,
            'audit_comment': self.audit_comment,
            'images': self.get_images(),
            'view_count': self.view_count,
            'favorite_count': self.favorite_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_seller:
            data['seller'] = self.seller.to_dict() if self.seller else None
        return data


class Message(db.Model):
    """消息模型"""
    __tablename__ = 'messages'
    
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    account_id = db.Column(db.Integer, db.ForeignKey('game_accounts.id'), nullable=True)  # 关联的账号
    content = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(20), default='text', nullable=False)  # text, system
    is_read = db.Column(db.Boolean, default=False, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'sender_id': self.sender_id,
            'receiver_id': self.receiver_id,
            'account_id': self.account_id,
            'content': self.content,
            'message_type': self.message_type,
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'sender': self.sender.to_dict() if self.sender else None,
        }


class AuditLog(db.Model):
    """审核日志模型"""
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey('game_accounts.id'), nullable=False, index=True)
    auditor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action = db.Column(db.String(20), nullable=False)  # approve, reject, edit
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'account_id': self.account_id,
            'auditor_id': self.auditor_id,
            'action': self.action,
            'comment': self.comment,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class Order(db.Model):
    """订单模型"""
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    order_no = db.Column(db.String(50), unique=True, nullable=False, index=True)  # 订单号
    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    account_id = db.Column(db.Integer, db.ForeignKey('game_accounts.id'), nullable=False, index=True)
    
    # 订单信息
    price = db.Column(db.Float, nullable=False)  # 成交价格
    status = db.Column(db.String(20), default='pending', nullable=False, index=True)  # pending, paid, shipped, completed, cancelled, refunded
    payment_method = db.Column(db.String(50), nullable=True)  # 支付方式
    payment_time = db.Column(db.DateTime, nullable=True)  # 支付时间
    completed_time = db.Column(db.DateTime, nullable=True)  # 完成时间
    
    # 备注
    buyer_note = db.Column(db.Text, nullable=True)  # 买家备注
    seller_note = db.Column(db.Text, nullable=True)  # 卖家备注
    
    # 评价
    buyer_rating = db.Column(db.Integer, nullable=True)  # 买家评分 1-5
    buyer_comment = db.Column(db.Text, nullable=True)  # 买家评价
    seller_rating = db.Column(db.Integer, nullable=True)  # 卖家评分 1-5
    seller_comment = db.Column(db.Text, nullable=True)  # 卖家评价
    
    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @staticmethod
    def generate_order_no():
        """生成订单号"""
        import time
        return f"ORD{int(time.time() * 1000)}"
    
    def to_dict(self, include_account=False, include_buyer=False, include_seller=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'order_no': self.order_no,
            'buyer_id': self.buyer_id,
            'seller_id': self.seller_id,
            'account_id': self.account_id,
            'price': self.price,
            'status': self.status,
            'payment_method': self.payment_method,
            'payment_time': self.payment_time.isoformat() if self.payment_time else None,
            'completed_time': self.completed_time.isoformat() if self.completed_time else None,
            'buyer_note': self.buyer_note,
            'seller_note': self.seller_note,
            'buyer_rating': self.buyer_rating,
            'buyer_comment': self.buyer_comment,
            'seller_rating': self.seller_rating,
            'seller_comment': self.seller_comment,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_account:
            data['account'] = self.account.to_dict() if self.account else None
        if include_buyer:
            data['buyer'] = self.buyer.to_dict() if self.buyer else None
        if include_seller:
            data['seller'] = self.seller.to_dict() if self.seller else None
        return data


class Banner(db.Model):
    """轮播图模型"""
    __tablename__ = 'banners'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=True)  # 标题
    description = db.Column(db.Text, nullable=True)  # 描述
    image_url = db.Column(db.String(500), nullable=False)  # 图片URL
    link_url = db.Column(db.String(500), nullable=True)  # 点击跳转链接
    sort_order = db.Column(db.Integer, default=0, nullable=False)  # 排序
    is_active = db.Column(db.Boolean, default=True, nullable=False)  # 是否启用
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'image_url': self.image_url,
            'link_url': self.link_url,
            'sort_order': self.sort_order,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from datetime import timedelta
import os

# 初始化Flask应用
app = Flask(__name__)

# 配置
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///game_account.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
app.config['JWT_TOKEN_LOCATION'] = ['headers']
app.config['JWT_HEADER_NAME'] = 'Authorization'
app.config['JWT_HEADER_TYPE'] = 'Bearer'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

from models import db, User, GameAccount, Message, AuditLog, Order, Banner

# 初始化扩展
db.init_app(app)
jwt = JWTManager(app)

# 配置CORS，正确处理OPTIONS请求
CORS(app, 
     resources={r"/api/*": {"origins": "*"}},
     supports_credentials=True,
     allow_headers=["Content-Type", "Authorization", "X-Requested-With"],
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
     expose_headers=["Content-Type"])

# JWT错误处理
@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({'error': 'Token已过期'}), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    # 打印调试信息
    try:
        auth_header = request.headers.get('Authorization', '') if request else 'N/A'
        print(f"[DEBUG] Invalid token error: {str(error)}")
        print(f"[DEBUG] Request path: {request.path if request else 'N/A'}")
        print(f"[DEBUG] Authorization header: {auth_header[:50] if auth_header != 'N/A' else 'N/A'}")
        print(f"[DEBUG] JWT_SECRET_KEY exists: {bool(app.config.get('JWT_SECRET_KEY'))}")
    except Exception as e:
        print(f"[DEBUG] Error in invalid_token_callback: {str(e)}")
    return jsonify({'error': 'Token无效，请重新登录'}), 422

@jwt.unauthorized_loader
def missing_token_callback(error):
    return jsonify({'error': '缺少Token'}), 401

# 创建上传文件夹
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# 导入路由
from routes.auth import auth_bp
from routes.accounts import accounts_bp
from routes.messages import messages_bp
from routes.admin import admin_bp
from routes.analytics import analytics_bp
from routes.orders import orders_bp
from routes.banners import banners_bp
from routes.upload import upload_bp

# 注册蓝图
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(accounts_bp, url_prefix='/api/accounts')
app.register_blueprint(messages_bp, url_prefix='/api/messages')
app.register_blueprint(admin_bp, url_prefix='/api/admin')
app.register_blueprint(analytics_bp, url_prefix='/api/analytics')
app.register_blueprint(orders_bp, url_prefix='/api/orders')
app.register_blueprint(banners_bp, url_prefix='/api/banners')
app.register_blueprint(upload_bp, url_prefix='/api/upload')

# 静态文件路由（用于访问上传的图片）
from flask import send_from_directory

@app.route('/uploads/images/<path:filename>')
def uploaded_file(filename):
    """提供上传图片的访问"""
    upload_folder = os.path.join(app.config['UPLOAD_FOLDER'], 'images')
    return send_from_directory(upload_folder, filename)

# 创建数据库表
def create_tables():
    with app.app_context():
        db.create_all()
        # 创建默认管理员账户
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@example.com',
                password_hash=User.hash_password('admin123'),
                role='admin',
                is_active=True
            )
            db.session.add(admin)
            db.session.commit()
            print("默认管理员账户已创建: admin / admin123")

@app.route('/')
def index():
    return {'message': '王者荣耀游戏账号购买平台 API', 'version': '1.0.0'}

# 处理OPTIONS请求
@app.before_request
def handle_preflight():
    if request.method == "OPTIONS":
        response = jsonify({'status': 'ok'})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type, Authorization, X-Requested-With')
        response.headers.add('Access-Control-Max-Age', '3600')
        return response

if __name__ == '__main__':
    create_tables()
    app.run(debug=True, host='0.0.0.0', port=5000)

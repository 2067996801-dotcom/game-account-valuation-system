"""
文件上传路由
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from routes.utils import get_current_user_id

upload_bp = Blueprint('upload', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@upload_bp.route('/image', methods=['POST'])
@jwt_required()
def upload_image():
    """上传图片"""
    try:
        user_id = get_current_user_id()
        
        if 'file' not in request.files:
            return jsonify({'error': '没有文件'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': '不支持的文件格式，仅支持：png, jpg, jpeg, gif, webp'}), 400
        
        # 检查文件大小（5MB）
        file.seek(0, os.SEEK_END)
        file_length = file.tell()
        file.seek(0)
        if file_length > 5 * 1024 * 1024:
            return jsonify({'error': '文件大小不能超过5MB'}), 400
        
        # 生成安全的文件名
        filename = secure_filename(file.filename)
        # 添加时间戳和用户ID避免重名
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        filename = f"{user_id}_{timestamp}_{filename}"
        
        # 创建上传目录
        upload_folder = os.path.join('uploads', 'images')
        os.makedirs(upload_folder, exist_ok=True)
        
        # 保存文件
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)
        
        # 返回URL（相对路径，前端需要拼接完整URL）
        url = f"/uploads/images/{filename}"
        
        return jsonify({
            'message': '上传成功',
            'url': url,
            'filename': filename
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'上传失败: {str(e)}'}), 500

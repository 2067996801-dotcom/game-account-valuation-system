"""
路由工具函数
"""
from flask_jwt_extended import get_jwt_identity

def get_current_user_id():
    """
    获取当前登录用户的ID（整数类型）
    从JWT token中获取identity并转换为整数
    """
    user_id_str = get_jwt_identity()
    # JWT identity 返回的是字符串，需要转换为整数
    return int(user_id_str) if isinstance(user_id_str, str) else user_id_str

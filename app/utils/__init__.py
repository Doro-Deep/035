"""
图像识别与特征提取系统 - 工具函数模块
包含通用的工具函数：密码加密、文件处理、权限检查等
"""
import os
import uuid
import hashlib
from datetime import datetime
from flask import current_app, abort
from flask_login import current_user
from functools import wraps
from werkzeug.utils import secure_filename


def hash_password(password):
    """
    使用SHA-256加密密码
    
    Args:
        password: 原始密码字符串
        
    Returns:
        str: 加密后的密码哈希值
    """
    # 使用SHA-256进行哈希
    password_bytes = password.encode('utf-8')
    salt = current_app.config.get('SECRET_KEY', 'default_salt').encode('utf-8')
    hash_obj = hashlib.pbkdf2_hmac('sha256', password_bytes, salt, 100000)
    return hash_obj.hex()


def verify_password(stored_hash, password):
    """
    验证密码
    
    Args:
        stored_hash: 存储的密码哈希
        password: 用户输入的密码
        
    Returns:
        bool: 密码是否匹配
    """
    return hash_password(password) == stored_hash


def generate_unique_filename(filename):
    """
    生成唯一的文件名，避免文件名冲突
    
    Args:
        filename: 原始文件名
        
    Returns:
        str: 唯一的文件名（包含UUID）
    """
    # 获取文件扩展名
    ext = os.path.splitext(filename)[1].lower()
    # 生成唯一的文件名：UUID + 原始扩展名
    unique_name = f"{uuid.uuid4().hex}{ext}"
    return unique_name


def allowed_file(filename):
    """
    检查文件扩展名是否允许
    
    Args:
        filename: 文件名
        
    Returns:
        bool: 文件是否允许上传
    """
    from flask import current_app
    allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'})
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions


def save_uploaded_file(file, subfolder=None):
    """
    保存上传的文件
    
    Args:
        file: Flask的FileStorage对象
        subfolder: 子文件夹名称（可选）
        
    Returns:
        dict: 包含文件信息的字典
            - original_filename: 原始文件名
            - saved_filename: 保存后的文件名
            - file_path: 完整文件路径
            - file_size: 文件大小（字节）
            - file_type: 文件类型
    """
    from flask import current_app
    
    # 检查文件
    if not file or not allowed_file(file.filename):
        return None
    
    # 获取上传目录
    upload_folder = current_app.config['UPLOAD_FOLDER']
    if subfolder:
        upload_folder = os.path.join(upload_folder, subfolder)
        os.makedirs(upload_folder, exist_ok=True)
    
    # 生成唯一文件名
    original_filename = secure_filename(file.filename)
    saved_filename = generate_unique_filename(original_filename)
    file_path = os.path.join(upload_folder, saved_filename)
    
    # 保存文件
    file.save(file_path)
    
    # 获取文件信息
    file_size = os.path.getsize(file_path)
    file_type = f"image/{os.path.splitext(saved_filename)[1][1:].lower()}"
    
    return {
        'original_filename': original_filename,
        'saved_filename': saved_filename,
        'file_path': file_path,
        'file_size': file_size,
        'file_type': file_type
    }


def get_result_path(filename, operation_type):
    """
    生成结果图像的保存路径
    
    Args:
        filename: 原始文件名
        operation_type: 操作类型（如 'detect', 'face_detect'）
        
    Returns:
        str: 结果图像的完整路径
    """
    from flask import current_app
    
    result_folder = current_app.config['RESULT_FOLDER']
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    ext = os.path.splitext(filename)[1]
    result_name = f"{operation_type}_{timestamp}_{uuid.uuid4().hex[:8]}{ext}"
    
    return os.path.join(result_folder, result_name)


def permission_required(permission_name):
    """
    权限检查装饰器
    用于限制只有具有特定权限的用户才能访问路由
    
    Args:
        permission_name: 权限名称
        
    Returns:
        function: 装饰器函数
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401)  # 未认证
            if not current_user.has_permission(permission_name):
                abort(403)  # 权限不足
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def role_required(role_name):
    """
    角色检查装饰器
    用于限制只有具有特定角色的用户才能访问路由
    
    Args:
        role_name: 角色名称
        
    Returns:
        function: 装饰器函数
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401)  # 未认证
            if not current_user.has_role(role_name):
                abort(403)  # 权限不足
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def format_file_size(size_bytes):
    """
    格式化文件大小（将字节转换为可读格式）
    
    Args:
        size_bytes: 文件大小（字节）
        
    Returns:
        str: 格式化的文件大小字符串（如 "1.5 MB"）
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    import math
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    
    return f"{s} {size_names[i]}"


def get_image_info(image_path):
    """
    获取图像基本信息
    
    Args:
        image_path: 图像文件路径
        
    Returns:
        dict: 图像信息字典
            - width: 宽度
            - height: 高度
            - format: 格式
            - mode: 模式
            - size: 文件大小
    """
    try:
        from PIL import Image
        img = Image.open(image_path)
        
        return {
            'width': img.width,
            'height': img.height,
            'format': img.format,
            'mode': img.mode,
            'size': os.path.getsize(image_path)
        }
    except Exception as e:
        return {'error': str(e)}


def safe_json_loads(json_string, default=None):
    """
    安全的JSON解析函数
    
    Args:
        json_string: JSON字符串
        default: 解析失败时的默认值
        
    Returns:
        dict/list: 解析结果或默认值
    """
    import json
    try:
        return json.loads(json_string) if json_string else default
    except (json.JSONDecodeError, TypeError):
        return default

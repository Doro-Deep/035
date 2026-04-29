"""
图像识别与特征提取系统 - 路由模块
包含所有HTTP路由处理：
- 主页路由 (main)
- 用户认证路由 (auth)
- 图像处理路由 (image)
- 历史记录路由 (history)
- 管理员路由 (admin)
"""
from app.routes.main import main_bp
from app.routes.auth import auth_bp
from app.routes.image import image_bp
from app.routes.history import history_bp
from app.routes.admin import admin_bp

__all__ = [
    'main_bp',
    'auth_bp',
    'image_bp',
    'history_bp',
    'admin_bp'
]

"""
图像识别与特征提取系统 - 配置文件
包含数据库配置、文件上传配置、权限配置等
"""
import os
from datetime import timedelta

# 获取项目根目录
BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


class Config:
    """基础配置类"""
    
    # Flask 密钥（用于会话安全）
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'image-recognition-system-secret-key-2024'
    
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'instance', 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False  # 是否打印SQL语句，生产环境设为False
    
    # 文件上传配置
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    RESULT_FOLDER = os.path.join(BASE_DIR, 'results')
    DATABASE_DIR = os.path.join(BASE_DIR, 'instance')
    EXPORT_FOLDER = os.path.join(BASE_DIR, 'exports')
    
    # 允许的文件扩展名
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
    
    # 最大上传文件大小（16MB）
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # 批量处理配置
    BATCH_MAX_IMAGES = 20  # 批量处理最大图片数
    
    # 会话配置
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)  # 会话有效期2小时
    SESSION_COOKIE_SECURE = False  # 生产环境应设为True（使用HTTPS）
    SESSION_COOKIE_HTTPONLY = True  # 防止JavaScript访问cookie
    
    # 图像识别模型配置
    OBJECT_DETECTION_MODEL = 'yolov8n.pt'  # YOLOv8模型（nano版本）
    FACE_DETECTION_MODEL = 'haarcascade_frontalface_default.xml'  # OpenCV人脸检测模型
    FEATURE_EXTRACTION_MODEL = 'resnet50'  # 特征提取模型
    
    # 相似度阈值
    SIMILARITY_THRESHOLD = 0.7  # 相似度阈值，高于此值认为相似
    
    # 日志配置
    LOG_FOLDER = os.path.join(BASE_DIR, 'logs')
    LOG_LEVEL = 'INFO'
    
    # 权限配置
    ROLES_CONFIG = {
        'admin': {
            'description': '系统管理员',
            'permissions': ['all']  # 所有权限
        },
        'editor': {
            'description': '高级用户',
            'permissions': ['upload', 'detect', 'face_detect', 'feature_extract', 
                           'compare', 'preprocess', 'annotate', 'batch', 'history']
        },
        'user': {
            'description': '普通用户',
            'permissions': ['upload', 'detect', 'face_detect', 'feature_extract', 
                           'compare', 'history']
        }
    }


class DevelopmentConfig(Config):
    """开发环境配置"""
    
    DEBUG = True
    SQLALCHEMY_ECHO = True  # 开发环境打印SQL语句便于调试
    LOG_LEVEL = 'DEBUG'


class TestingConfig(Config):
    """测试环境配置"""
    
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'  # 内存数据库
    WTF_CSRF_ENABLED = False  # 测试时禁用CSRF保护


class ProductionConfig(Config):
    """生产环境配置"""
    
    DEBUG = False
    SESSION_COOKIE_SECURE = True  # 生产环境使用HTTPS
    SQLALCHEMY_ECHO = False
    LOG_LEVEL = 'WARNING'


# 配置字典，便于根据环境选择配置
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    
    'default': DevelopmentConfig
}

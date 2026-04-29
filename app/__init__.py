"""
图像识别与特征提取系统 - 应用初始化
负责创建Flask应用实例，初始化扩展，注册蓝图
"""
from flask import Flask
import os

# 尝试导入扩展，优雅处理缺少依赖的情况
missing_deps = []

try:
    from flask_sqlalchemy import SQLAlchemy
except ImportError:
    missing_deps.append('flask_sqlalchemy')
    SQLAlchemy = None

try:
    from flask_login import LoginManager
except ImportError:
    missing_deps.append('flask_login')
    LoginManager = None

try:
    from flask_migrate import Migrate
except ImportError:
    missing_deps.append('flask_migrate')
    Migrate = None

try:
    from flask_bcrypt import Bcrypt
except ImportError:
    missing_deps.append('flask_bcrypt')
    Bcrypt = None

# 检查是否缺少关键依赖
if missing_deps:
    print("=" * 60)
    print("警告：缺少必要的依赖包！")
    print("=" * 60)
    print(f"缺少的依赖: {', '.join(missing_deps)}")
    print("\n请运行以下命令安装依赖:")
    print("  pip install -r requirements.txt")
    print("\n或者单独安装:")
    for dep in missing_deps:
        print(f"  pip install {dep.replace('_', '-')}")
    print("=" * 60)
    raise ImportError(f"缺少必要的依赖: {', '.join(missing_deps)}")

# 初始化扩展
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate() if Migrate else None
bcrypt = Bcrypt()


def create_app(config_class='config.Config'):
    """
    创建Flask应用工厂函数
    
    Args:
        config_class: 配置类路径
        
    Returns:
        Flask: 配置好的Flask应用实例
    """
    app = Flask(__name__)
    
    # 加载配置
    app.config.from_object(config_class)
    
    # 确保必要的目录存在
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['RESULT_FOLDER'], exist_ok=True)
    os.makedirs(app.config['DATABASE_DIR'], exist_ok=True)
    os.makedirs(app.config['EXPORT_FOLDER'], exist_ok=True)
    
    # 初始化扩展
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    
    # 配置登录管理器
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录后再访问此页面。'
    login_manager.login_message_category = 'warning'
    
    # 导入并注册蓝图
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.image import image_bp
    from app.routes.history import history_bp
    from app.routes.admin import admin_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(image_bp, url_prefix='/image')
    app.register_blueprint(history_bp, url_prefix='/history')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # 导入模型以确保迁移能够检测到
    from app.models import User, RecognitionHistory
    
    # 用户加载回调
    @login_manager.user_loader
    def load_user(user_id):
        """
        Flask-Login的用户加载回调函数
        根据用户ID从数据库加载用户对象
        
        Args:
            user_id: 用户ID（字符串）
            
        Returns:
            User: 用户对象，如果不存在则返回None
        """
        return User.query.get(int(user_id))
    
    # 创建数据库表（在应用上下文内）
    with app.app_context():
        db.create_all()
        
        # 初始化管理员账户（如果不存在）
        from app.models import User, Role
        admin_role = Role.query.filter_by(name='admin').first()
        if not admin_role:
            admin_role = Role(name='admin', description='系统管理员，拥有所有权限')
            db.session.add(admin_role)
        
        editor_role = Role.query.filter_by(name='editor').first()
        if not editor_role:
            editor_role = Role(name='editor', description='高级用户，可以使用所有功能')
            db.session.add(editor_role)
        
        user_role = Role.query.filter_by(name='user').first()
        if not user_role:
            user_role = Role(name='user', description='普通用户，可使用基础功能')
            db.session.add(user_role)
        
        # 创建默认管理员
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            from app.utils import hash_password
            admin = User(
                username='admin',
                email='admin@example.com',
                password_hash=hash_password('admin123'),
                is_active=True
            )
            admin.roles.append(admin_role)
            db.session.add(admin)
        
        db.session.commit()
    
    return app

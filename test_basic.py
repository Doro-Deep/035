"""
系统基本功能测试脚本
用于验证项目的模块导入和基本功能是否正常
"""
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

print("=" * 60)
print("图像识别与特征提取系统 - 基本功能测试")
print("=" * 60)
print(f"Python版本: {sys.version}")
print(f"项目路径: {os.path.abspath(__file__)}")
print("=" * 60)

# 测试1: 导入配置模块
print("\n[测试1] 导入配置模块...")
try:
    from config import Config, config
    print("  [OK] 配置模块导入成功")
    print(f"  - 支持的配置: {list(config.keys())}")
    print(f"  - 默认上传目录: {Config.UPLOAD_FOLDER}")
except Exception as e:
    print(f"  [FAIL] 导入失败: {e}")

# 测试2: 导入工具函数模块
print("\n[测试2] 导入工具函数模块...")
try:
    from app.utils import hash_password, verify_password, allowed_file
    print("  [OK] 工具函数模块导入成功")
    
    # 测试密码加密
    test_password = "test123"
    hashed = hash_password(test_password)
    print(f"  - 密码加密测试: 完成 (哈希长度: {len(hashed)} 字符)")
    
    # 测试密码验证
    is_valid = verify_password(hashed, test_password)
    print(f"  - 密码验证测试: {'通过' if is_valid else '失败'}")
    
    # 测试文件类型检查
    print(f"  - 文件类型检查: test.jpg={allowed_file('test.jpg')}, test.txt={allowed_file('test.txt')}")
except Exception as e:
    print(f"  [FAIL] 导入失败: {e}")

# 测试3: 导入数据模型
print("\n[测试3] 导入数据模型...")
try:
    from app.models import User, Role, Permission, RecognitionHistory
    print("  [OK] 数据模型导入成功")
    print("  - 模型: User, Role, Permission, RecognitionHistory")
except Exception as e:
    print(f"  [FAIL] 导入失败: {e}")

# 测试4: 导入服务模块
print("\n[测试4] 导入服务模块...")
try:
    from app.services import (
        ObjectDetector, FaceDetector, FeatureExtractor, 
        ImagePreprocessor, ImageAnnotator
    )
    print("  [OK] 服务模块导入成功")
    print("  - 服务: ObjectDetector, FaceDetector, FeatureExtractor")
    print("  - 服务: ImagePreprocessor, ImageAnnotator")
except Exception as e:
    print(f"  [FAIL] 导入失败: {e}")

# 测试5: 导入路由模块
print("\n[测试5] 导入路由模块...")
try:
    from app.routes import main_bp, auth_bp, image_bp, history_bp, admin_bp
    print("  [OK] 路由模块导入成功")
    print("  - 蓝图: main_bp, auth_bp, image_bp, history_bp, admin_bp")
except Exception as e:
    print(f"  [FAIL] 导入失败: {e}")

# 测试6: 创建Flask应用
print("\n[测试6] 创建Flask应用...")
try:
    from app import create_app
    app = create_app()
    
    print("  [OK] Flask应用创建成功")
    print(f"  - 应用名称: {app.name}")
    print(f"  - 调试模式: {app.debug}")
    print(f"  - 数据库URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print(f"  - 注册的蓝图: {[bp.name for bp in app.blueprints.values()]}")
    
except Exception as e:
    print(f"  [FAIL] 创建失败: {e}")
    import traceback
    traceback.print_exc()

# 测试7: 测试配置的目录创建
print("\n[测试7] 目录结构检查...")
try:
    directories = [
        'uploads',
        'results', 
        'instance',
        'exports',
        'logs'
    ]
    
    for directory in directories:
        dir_path = os.path.join(os.path.dirname(__file__), directory)
        if os.path.exists(dir_path):
            print(f"  [OK] 目录已存在: {directory}")
        else:
            print(f"  - 目录将在运行时创建: {directory}")
            
except Exception as e:
    print(f"  [FAIL] 检查失败: {e}")

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)
print("""
下一步操作建议:
1. 安装依赖包: pip install -r requirements.txt
2. 运行系统: python run.py
3. 访问浏览器: http://localhost:5000
4. 默认管理员账户: admin / admin123

注意事项:
- 安装 ultralytics 包将启用真实的YOLOv8物体识别
- 不安装 ultralytics 时系统将使用模拟模式（适合学习界面）
- 首次运行会自动创建SQLite数据库和必要的目录
""")

"""
图像识别与特征提取系统 - 应用入口文件
运行此文件启动Web服务器
"""
import os
import sys

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app
from config import config

# 确定运行环境
env = os.environ.get('FLASK_ENV', 'development')

# 创建应用
app = create_app(config_class=config[env])

# 添加模板过滤器
@app.template_filter('basename')
def basename(path):
    """
    从路径中获取文件名
    
    Args:
        path: 文件路径
        
    Returns:
        str: 文件名
    """
    if path:
        return os.path.basename(path)
    return ''


@app.template_filter('format_size')
def format_size(size_bytes):
    """
    格式化文件大小
    
    Args:
        size_bytes: 文件大小（字节）
        
    Returns:
        str: 格式化的文件大小
    """
    if size_bytes is None:
        return '-'
    
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"


# 主页路由（用于测试）
@app.route('/test')
def test():
    """测试路由"""
    return '图像识别系统运行正常！'


# 错误处理
@app.errorhandler(404)
def page_not_found(e):
    """404错误处理"""
    from flask import render_template
    return render_template('errors/404.html'), 404


@app.errorhandler(403)
def permission_denied(e):
    """403权限错误处理"""
    from flask import render_template, flash, redirect, url_for
    flash('您没有权限访问此页面。', 'danger')
    return redirect(url_for('main.index'))


@app.errorhandler(500)
def internal_server_error(e):
    """500服务器错误处理"""
    from flask import render_template
    return render_template('errors/500.html'), 500


if __name__ == '__main__':
    # 打印启动信息
    print('=' * 60)
    print('图像识别与特征提取系统')
    print('=' * 60)
    print(f'运行环境: {env}')
    print(f'调试模式: {app.debug}')
    print(f'数据库: {app.config["SQLALCHEMY_DATABASE_URI"]}')
    print(f'上传目录: {app.config["UPLOAD_FOLDER"]}')
    print(f'结果目录: {app.config["RESULT_FOLDER"]}')
    print('=' * 60)
    print('访问地址: http://localhost:5000')
    print('默认管理员账户: admin / admin123')
    print('=' * 60)
    
    # 运行应用
    app.run(
        host='0.0.0.0',  # 允许从任何IP访问
        port=5000,
        debug=True  # 开发环境开启调试
    )

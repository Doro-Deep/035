"""
图像识别与特征提取系统 - 主页蓝图
负责显示主页、仪表板等页面

优化说明：
1. 统一根路径和仪表盘逻辑，避免重复
2. 操作统计基于全部历史数据计算，而非仅最近几条
3. 帮助和关于页面内容优先从数据库读取，支持动态配置
"""
from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from sqlalchemy import func
from app.models import RecognitionHistory, SystemConfig, db, OPERATION_NAMES

# 创建主页蓝图
main_bp = Blueprint('main', __name__)


def get_dashboard_data(user_id):
    """
    统一获取仪表板数据的函数
    基于全部历史数据进行统计
    
    Args:
        user_id: 用户ID
        
    Returns:
        dict: 包含仪表板数据的字典
    """
    # 1. 总识别次数
    total_count = RecognitionHistory.query.filter_by(user_id=user_id).count()
    
    # 2. 最近的10条记录（用于显示）
    recent_histories = RecognitionHistory.query.filter_by(
        user_id=user_id
    ).order_by(RecognitionHistory.created_at.desc()).limit(10).all()
    
    # 3. 按操作类型统计（使用数据库聚合查询，基于全部数据）
    # 使用 SQLAlchemy 的 func.count() 和 group_by() 进行高效统计
    operation_stats_raw = db.session.query(
        RecognitionHistory.operation_type,
        func.count(RecognitionHistory.id).label('count')
    ).filter(
        RecognitionHistory.user_id == user_id
    ).group_by(
        RecognitionHistory.operation_type
    ).all()
    
    # 转换为字典格式，并使用统一的操作类型名称映射
    operation_stats = {}
    for op_type, count in operation_stats_raw:
        operation_stats[op_type] = count
    
    return {
        'history_count': total_count,
        'recent_histories': recent_histories,
        'operation_stats': operation_stats,
        'operation_names': OPERATION_NAMES
    }


def get_default_about_features():
    """
    获取关于页面的默认功能列表（数据库中没有配置时使用）
    
    Returns:
        list: 默认功能列表
    """
    return [
        {
            'icon': 'fa-camera',
            'title': '图片上传',
            'description': '支持多种图片格式上传，包括JPG、PNG、GIF等。'
        },
        {
            'icon': 'fa-object-group',
            'title': '物体识别',
            'description': '使用先进的深度学习模型识别图像中的多种物体。'
        },
        {
            'icon': 'fa-user-circle',
            'title': '人脸检测',
            'description': '准确检测图像中的人脸并提取人脸特征。'
        },
        {
            'icon': 'fa-code-branch',
            'title': '特征提取',
            'description': '提取图像的深层特征，用于相似度对比和检索。'
        },
        {
            'icon': 'fa-balance-scale',
            'title': '相似度对比',
            'description': '计算两张图像的相似度，支持图像检索。'
        },
        {
            'icon': 'fa-cut',
            'title': '图像预处理',
            'description': '支持图像裁剪、缩放、旋转等预处理操作。'
        },
        {
            'icon': 'fa-highlighter',
            'title': '结果标注',
            'description': '在图像上标注识别结果，便于可视化查看。'
        },
        {
            'icon': 'fa-layer-group',
            'title': '批量识别',
            'description': '支持批量上传和识别多张图片，提高效率。'
        },
        {
            'icon': 'fa-history',
            'title': '历史记录',
            'description': '保存所有识别历史，支持查询和导出。'
        }
    ]


def get_default_help_items():
    """
    获取帮助页面的默认问题列表（数据库中没有配置时使用）
    
    Returns:
        list: 默认帮助列表
    """
    return [
        {
            'question': '如何上传图片？',
            'answer': '登录后，点击导航栏的"上传图片"按钮，选择本地图片文件即可上传。支持JPG、PNG、GIF、BMP、WebP等格式。'
        },
        {
            'question': '支持哪些识别功能？',
            'answer': '系统支持物体识别、人脸检测、特征提取、相似度对比等多种图像识别功能。您可以在上传图片后选择相应的识别操作。'
        },
        {
            'question': '如何查看识别历史？',
            'answer': '登录后，点击导航栏的"历史记录"可以查看您所有的识别历史记录，包括图片、识别结果和操作时间。'
        },
        {
            'question': '如何批量识别图片？',
            'answer': '在"批量识别"页面，您可以同时上传多张图片，系统会自动批量处理并返回所有结果。'
        },
        {
            'question': '忘记密码怎么办？',
            'answer': '如果忘记密码，请联系管理员重置密码。管理员可以在后台管理界面管理用户账户。'
        },
        {
            'question': '支持哪些图片格式？',
            'answer': '系统支持常见的图片格式，包括：JPG、JPEG、PNG、GIF、BMP、WebP。单张图片大小不能超过16MB。'
        }
    ]


@main_bp.route('/')
def index():
    """
    主页
    未登录用户显示欢迎页面，已登录用户重定向到仪表板
    """
    # 如果用户已登录，重定向到仪表板（统一入口，避免重复逻辑）
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    # 未登录用户显示欢迎页面
    return render_template('main/index.html')


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """
    用户仪表板
    显示用户的识别统计和功能入口
    
    优化：使用统一的 get_dashboard_data 函数获取数据
    统计基于全部历史数据，而非仅最近几条
    """
    # 使用统一的函数获取数据
    data = get_dashboard_data(current_user.id)
    
    return render_template(
        'main/dashboard.html',
        history_count=data['history_count'],
        recent_histories=data['recent_histories'],
        operation_stats=data['operation_stats'],
        operation_names=data['operation_names']
    )


@main_bp.route('/about')
def about():
    """
    关于页面
    显示系统介绍和功能说明
    
    优化：优先从数据库读取配置，如果没有则使用默认值
    """
    # 尝试从数据库读取关于页面配置
    # 配置分类: 'about'
    # 配置键: 'about_title', 'about_features' (JSON格式)
    
    # 读取自定义标题（如果有）
    about_title = SystemConfig.get_config('about_title', '核心功能')
    
    # 读取功能列表（JSON格式存储）
    about_features = SystemConfig.get_config('about_features')
    
    # 如果数据库中没有配置，使用默认值
    if about_features is None:
        about_features = get_default_about_features()
    
    return render_template('main/about.html', features=about_features, about_title=about_title)


@main_bp.route('/contact')
def contact():
    """
    联系页面
    支持从数据库读取配置
    """
    # 从数据库读取联系信息
    contact_info = SystemConfig.get_config('contact_info', {})
    
    # 如果没有配置，使用默认信息
    if not contact_info:
        contact_info = {
            'email': 'contact@example.com',
            'phone': '+86 123 4567 8900',
            'address': '中国'
        }
    
    return render_template('main/contact.html', contact_info=contact_info)


@main_bp.route('/help')
def help():
    """
    帮助页面
    显示常见问题解答
    
    优化：优先从数据库读取配置，如果没有则使用默认值
    """
    # 尝试从数据库读取帮助页面配置
    # 配置分类: 'help'
    # 配置键: 'help_title', 'help_items' (JSON格式)
    
    # 读取自定义标题（如果有）
    help_title = SystemConfig.get_config('help_title', '常见问题')
    
    # 读取帮助项目（JSON格式存储）
    help_items = SystemConfig.get_config('help_items')
    
    # 如果数据库中没有配置，使用默认值
    if help_items is None:
        help_items = get_default_help_items()
    
    return render_template('main/help.html', help_items=help_items, help_title=help_title)


# 便捷函数：初始化默认配置（可以在应用启动时调用）
def initialize_default_configs():
    """
    初始化默认配置到数据库
    这个函数应该在应用首次启动时调用，将默认配置写入数据库
    这样管理员就可以在后台修改这些配置
    """
    # 检查是否已经初始化过
    existing = SystemConfig.query.filter_by(key='about_features').first()
    if existing:
        return  # 已经初始化过，跳过
    
    # 1. 关于页面配置
    SystemConfig.set_config(
        key='about_title',
        value='核心功能',
        value_type='string',
        name='关于页面标题',
        description='关于页面显示的主标题',
        category='about'
    )
    
    SystemConfig.set_config(
        key='about_features',
        value=get_default_about_features(),
        value_type='json',
        name='关于页面功能列表',
        description='关于页面显示的功能特性列表（JSON格式）',
        category='about'
    )
    
    # 2. 帮助页面配置
    SystemConfig.set_config(
        key='help_title',
        value='常见问题',
        value_type='string',
        name='帮助页面标题',
        description='帮助页面显示的主标题',
        category='help'
    )
    
    SystemConfig.set_config(
        key='help_items',
        value=get_default_help_items(),
        value_type='json',
        name='帮助页面问题列表',
        description='帮助页面显示的常见问题列表（JSON格式）',
        category='help'
    )
    
    # 3. 联系页面配置
    SystemConfig.set_config(
        key='contact_info',
        value={
            'email': 'contact@example.com',
            'phone': '+86 123 4567 8900',
            'address': '中国'
        },
        value_type='json',
        name='联系信息',
        description='联系页面显示的联系方式（JSON格式）',
        category='contact'
    )
    
    # 4. 系统配置
    SystemConfig.set_config(
        key='dashboard_recent_count',
        value=10,
        value_type='integer',
        name='仪表板显示记录数',
        description='仪表板页面显示的最近记录数量',
        category='system'
    )
    
    SystemConfig.set_config(
        key='enable_anonymous_access',
        value=False,
        value_type='boolean',
        name='允许匿名访问',
        description='是否允许未登录用户访问某些页面',
        category='system'
    )
    
    db.session.commit()

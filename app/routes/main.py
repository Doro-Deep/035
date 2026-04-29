"""
图像识别与特征提取系统 - 主页蓝图
负责显示主页、仪表板等页面
"""
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import RecognitionHistory, db

# 创建主页蓝图
main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """
    主页
    显示系统概述和功能入口
    """
    # 如果用户已登录，显示仪表板数据
    if current_user.is_authenticated:
        # 获取用户的识别历史统计
        history_count = RecognitionHistory.query.filter_by(user_id=current_user.id).count()
        
        # 获取最近的5条记录
        recent_histories = RecognitionHistory.query.filter_by(
            user_id=current_user.id
        ).order_by(RecognitionHistory.created_at.desc()).limit(5).all()
        
        # 按操作类型统计
        operation_stats = {}
        for history in recent_histories:
            op_type = history.operation_type
            if op_type not in operation_stats:
                operation_stats[op_type] = 0
            operation_stats[op_type] += 1
        
        return render_template('main/dashboard.html',
                             history_count=history_count,
                             recent_histories=recent_histories,
                             operation_stats=operation_stats)
    
    # 未登录用户显示欢迎页面
    return render_template('main/index.html')


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """
    用户仪表板
    显示用户的识别统计和功能入口
    """
    # 获取用户的识别历史统计
    history_count = RecognitionHistory.query.filter_by(user_id=current_user.id).count()
    
    # 获取最近的10条记录
    recent_histories = RecognitionHistory.query.filter_by(
        user_id=current_user.id
    ).order_by(RecognitionHistory.created_at.desc()).limit(10).all()
    
    # 按操作类型统计
    operation_stats = {}
    for history in recent_histories:
        op_type = history.operation_type
        if op_type not in operation_stats:
            operation_stats[op_type] = 0
        operation_stats[op_type] += 1
    
    # 格式化操作类型名称
    operation_names = {
        'detect': '物体识别',
        'face_detect': '人脸检测',
        'feature_extract': '特征提取',
        'compare': '相似度对比',
        'preprocess': '图像预处理',
        'annotate': '结果标注',
        'batch': '批量识别'
    }
    
    return render_template('main/dashboard.html',
                         history_count=history_count,
                         recent_histories=recent_histories,
                         operation_stats=operation_stats,
                         operation_names=operation_names)


@main_bp.route('/about')
def about():
    """
    关于页面
    显示系统介绍和功能说明
    """
    features = [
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
    
    return render_template('main/about.html', features=features)


@main_bp.route('/contact')
def contact():
    """
    联系页面
    """
    return render_template('main/contact.html')


@main_bp.route('/help')
def help():
    """
    帮助页面
    """
    help_items = [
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
    
    return render_template('main/help.html', help_items=help_items)

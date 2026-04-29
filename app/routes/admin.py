"""
图像识别与特征提取系统 - 管理员蓝图
负责用户管理、系统配置等管理功能
"""
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
import json
from app.models import User, Role, RecognitionHistory, SystemConfig, db
from app.utils import role_required, hash_password

# 创建管理员蓝图
admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/')
@login_required
@role_required('admin')
def index():
    """
    管理员主页
    显示系统概览和统计信息
    """
    # 统计信息
    user_count = User.query.count()
    history_count = RecognitionHistory.query.count()
    
    # 最近的用户
    recent_users = User.query.order_by(User.created_at.desc()).limit(10).all()
    
    # 最近的识别记录
    recent_histories = RecognitionHistory.query.order_by(
        RecognitionHistory.created_at.desc()
    ).limit(10).all()
    
    # 按角色统计用户
    role_stats = db.session.query(
        Role.name,
        db.func.count(User.id).label('user_count')
    ).outerjoin(
        User, User.roles
    ).group_by(Role.name).all()
    
    return render_template(
        'admin/index.html',
        user_count=user_count,
        history_count=history_count,
        recent_users=recent_users,
        recent_histories=recent_histories,
        role_stats=role_stats
    )


@admin_bp.route('/users')
@login_required
@role_required('admin')
def users():
    """
    用户管理页面
    """
    # 获取查询参数
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    search = request.args.get('search', '')
    role_filter = request.args.get('role', '')
    
    # 构建查询
    query = User.query
    
    # 搜索
    if search:
        query = query.filter(
            db.or_(
                User.username.contains(search),
                User.email.contains(search)
            )
        )
    
    # 按角色筛选
    if role_filter:
        query = query.join(User.roles).filter(Role.name == role_filter)
    
    # 分页
    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    users = pagination.items
    
    # 获取所有角色
    roles = Role.query.all()
    
    return render_template(
        'admin/users.html',
        users=users,
        pagination=pagination,
        roles=roles,
        current_filters={
            'search': search,
            'role': role_filter,
            'per_page': per_page
        }
    )


@admin_bp.route('/user/create', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def user_create():
    """
    创建新用户
    """
    if request.method == 'POST':
        # 获取表单数据
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        role_ids = request.form.getlist('roles')
        
        # 验证输入
        errors = []
        
        if not username or len(username) < 3:
            errors.append('用户名至少需要3个字符。')
        
        if not email or '@' not in email:
            errors.append('请输入有效的邮箱地址。')
        
        if not password or len(password) < 6:
            errors.append('密码至少需要6个字符。')
        
        if password != confirm_password:
            errors.append('两次输入的密码不一致。')
        
        # 检查用户名和邮箱是否已存在
        if User.query.filter_by(username=username).first():
            errors.append('用户名已被使用。')
        
        if User.query.filter_by(email=email).first():
            errors.append('邮箱已被注册。')
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return redirect(url_for('admin.user_create'))
        
        # 创建用户
        try:
            new_user = User(
                username=username,
                email=email,
                password_hash=hash_password(password),
                is_active=request.form.get('is_active') == 'on'
            )
            
            # 分配角色
            for role_id in role_ids:
                role = Role.query.get(int(role_id))
                if role:
                    new_user.roles.append(role)
            
            db.session.add(new_user)
            db.session.commit()
            
            flash('用户创建成功！', 'success')
            return redirect(url_for('admin.users'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'创建用户失败: {str(e)}', 'danger')
            return redirect(url_for('admin.user_create'))
    
    # GET请求，显示创建表单
    roles = Role.query.all()
    return render_template('admin/user_form.html', user=None, roles=roles, is_edit=False)


@admin_bp.route('/user/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def user_edit(user_id):
    """
    编辑用户
    """
    user = User.query.get_or_404(user_id)
    
    # 不能编辑自己的角色
    if user.id == current_user.id:
        flash('不能编辑自己的账户角色。', 'warning')
        return redirect(url_for('admin.users'))
    
    if request.method == 'POST':
        # 更新基本信息
        email = request.form.get('email', '').strip()
        role_ids = request.form.getlist('roles')
        
        # 验证邮箱
        if not email or '@' not in email:
            flash('请输入有效的邮箱地址。', 'danger')
            return redirect(url_for('admin.user_edit', user_id=user_id))
        
        # 检查邮箱是否已被其他用户使用
        existing_user = User.query.filter_by(email=email).first()
        if existing_user and existing_user.id != user.id:
            flash('邮箱已被其他用户使用。', 'danger')
            return redirect(url_for('admin.user_edit', user_id=user_id))
        
        # 更新用户信息
        user.email = email
        user.is_active = request.form.get('is_active') == 'on'
        
        # 更新密码（如果提供）
        new_password = request.form.get('new_password', '')
        if new_password:
            confirm_password = request.form.get('confirm_password', '')
            if new_password != confirm_password:
                flash('两次输入的密码不一致。', 'danger')
                return redirect(url_for('admin.user_edit', user_id=user_id))
            if len(new_password) < 6:
                flash('密码至少需要6个字符。', 'danger')
                return redirect(url_for('admin.user_edit', user_id=user_id))
            
            user.password_hash = hash_password(new_password)
        
        # 更新角色
        user.roles = []
        for role_id in role_ids:
            role = Role.query.get(int(role_id))
            if role:
                user.roles.append(role)
        
        try:
            db.session.commit()
            flash('用户信息更新成功！', 'success')
            return redirect(url_for('admin.users'))
        except Exception as e:
            db.session.rollback()
            flash(f'更新用户失败: {str(e)}', 'danger')
            return redirect(url_for('admin.user_edit', user_id=user_id))
    
    # GET请求，显示编辑表单
    roles = Role.query.all()
    user_role_ids = [role.id for role in user.roles]
    return render_template(
        'admin/user_form.html',
        user=user,
        roles=roles,
        user_role_ids=user_role_ids,
        is_edit=True
    )


@admin_bp.route('/user/delete/<int:user_id>', methods=['POST'])
@login_required
@role_required('admin')
def user_delete(user_id):
    """
    删除用户
    """
    user = User.query.get_or_404(user_id)
    
    # 不能删除自己
    if user.id == current_user.id:
        flash('不能删除自己的账户。', 'danger')
        return redirect(url_for('admin.users'))
    
    try:
        # 删除用户的识别历史（可选，或者保留）
        # 这里选择保留历史记录，但可以根据需求修改
        
        db.session.delete(user)
        db.session.commit()
        
        flash('用户删除成功！', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'删除用户失败: {str(e)}', 'danger')
    
    return redirect(url_for('admin.users'))


@admin_bp.route('/user/toggle_active/<int:user_id>', methods=['POST'])
@login_required
@role_required('admin')
def user_toggle_active(user_id):
    """
    切换用户激活状态
    """
    user = User.query.get_or_404(user_id)
    
    # 不能禁用自己
    if user.id == current_user.id:
        flash('不能禁用自己的账户。', 'danger')
        return redirect(url_for('admin.users'))
    
    try:
        user.is_active = not user.is_active
        db.session.commit()
        
        status = '已激活' if user.is_active else '已禁用'
        flash(f'用户状态更新为: {status}', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'更新用户状态失败: {str(e)}', 'danger')
    
    return redirect(url_for('admin.users'))


@admin_bp.route('/roles')
@login_required
@role_required('admin')
def roles():
    """
    角色管理页面
    """
    roles = Role.query.all()
    return render_template('admin/roles.html', roles=roles)


@admin_bp.route('/system')
@login_required
@role_required('admin')
def system():
    """
    系统配置页面
    """
    import os
    from flask import current_app
    
    # 系统信息
    system_info = {
        'base_dir': current_app.config.get('BASE_DIR'),
        'upload_folder': current_app.config.get('UPLOAD_FOLDER'),
        'result_folder': current_app.config.get('RESULT_FOLDER'),
        'database_uri': current_app.config.get('SQLALCHEMY_DATABASE_URI'),
        'max_content_length': current_app.config.get('MAX_CONTENT_LENGTH'),
        'batch_max_images': current_app.config.get('BATCH_MAX_IMAGES'),
        'similarity_threshold': current_app.config.get('SIMILARITY_THRESHOLD'),
        'debug': current_app.debug
    }
    
    # 目录使用情况
    def get_directory_size(directory):
        """计算目录大小"""
        total = 0
        try:
            for entry in os.scandir(directory):
                if entry.is_file():
                    total += entry.stat().st_size
                elif entry.is_dir():
                    total += get_directory_size(entry.path)
        except:
            pass
        return total
    
    def format_size(size_bytes):
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.2f} PB"
    
    directory_usage = []
    for name, path in [
        ('上传目录', system_info['upload_folder']),
        ('结果目录', system_info['result_folder']),
    ]:
        if path and os.path.exists(path):
            size = get_directory_size(path)
            # 统计文件数量
            file_count = 0
            try:
                for _, _, files in os.walk(path):
                    file_count += len(files)
            except:
                pass
            
            directory_usage.append({
                'name': name,
                'path': path,
                'size': format_size(size),
                'size_bytes': size,
                'file_count': file_count
            })
    
    return render_template(
        'admin/system.html',
        system_info=system_info,
        directory_usage=directory_usage
    )


@admin_bp.route('/logs')
@login_required
@role_required('admin')
def logs():
    """
    系统日志页面
    """
    # 这里可以实现日志查看功能
    # 由于日志配置可能不同，这里只显示基本信息
    return render_template('admin/logs.html')


@admin_bp.route('/configs')
@login_required
@role_required('admin')
def configs():
    """
    系统配置管理页面
    显示所有可编辑的系统配置项
    """
    # 获取所有分类
    categories = db.session.query(SystemConfig.category).distinct().order_by(SystemConfig.category).all()
    categories = [c[0] for c in categories]
    
    # 按分类获取配置
    configs_by_category = {}
    for category in categories:
        configs_by_category[category] = SystemConfig.get_config_objects_by_category(category)
    
    # 分类名称映射
    category_names = {
        'about': '关于页面',
        'help': '帮助页面',
        'contact': '联系信息',
        'system': '系统设置'
    }
    
    return render_template(
        'admin/configs.html',
        categories=categories,
        configs_by_category=configs_by_category,
        category_names=category_names
    )


@admin_bp.route('/config/edit/<int:config_id>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def config_edit(config_id):
    """
    编辑系统配置项
    """
    config = SystemConfig.query.get_or_404(config_id)
    
    # 检查是否可编辑
    if not config.is_editable:
        flash('此配置项不可编辑。', 'danger')
        return redirect(url_for('admin.configs'))
    
    if request.method == 'POST':
        # 根据值类型获取并验证输入
        value_error = None
        
        try:
            if config.value_type == 'string':
                new_value = request.form.get('value', '').strip()
            elif config.value_type == 'text':
                new_value = request.form.get('value', '')
            elif config.value_type == 'integer':
                int_str = request.form.get('value', '').strip()
                new_value = int(int_str) if int_str else None
            elif config.value_type == 'float':
                float_str = request.form.get('value', '').strip()
                new_value = float(float_str) if float_str else None
            elif config.value_type == 'boolean':
                new_value = request.form.get('value') == 'on'
            elif config.value_type == 'json':
                json_str = request.form.get('value', '').strip()
                if json_str:
                    new_value = json.loads(json_str)
                else:
                    new_value = None
            else:
                new_value = request.form.get('value', '')
        except ValueError as e:
            value_error = f'输入值格式不正确: {str(e)}'
        except json.JSONDecodeError as e:
            value_error = f'JSON格式错误: {str(e)}'
        
        if value_error:
            flash(value_error, 'danger')
            return redirect(url_for('admin.config_edit', config_id=config_id))
        
        # 更新配置值
        try:
            config.value = new_value
            db.session.commit()
            flash('配置更新成功！', 'success')
            return redirect(url_for('admin.configs'))
        except Exception as e:
            db.session.rollback()
            flash(f'更新配置失败: {str(e)}', 'danger')
            return redirect(url_for('admin.config_edit', config_id=config_id))
    
    # GET请求，显示编辑表单
    # 准备显示值
    display_value = config.value
    if config.value_type == 'json' and display_value is not None:
        display_value = json.dumps(display_value, ensure_ascii=False, indent=2)
    
    # 值类型名称映射
    type_names = {
        'string': '字符串',
        'text': '文本',
        'integer': '整数',
        'float': '浮点数',
        'boolean': '布尔值',
        'json': 'JSON格式'
    }
    
    return render_template(
        'admin/config_edit.html',
        config=config,
        display_value=display_value,
        type_names=type_names
    )

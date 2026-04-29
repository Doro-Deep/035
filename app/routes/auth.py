"""
图像识别与特征提取系统 - 用户认证蓝图
负责用户登录、注册、登出、个人资料管理等功能
"""
from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from app.models import User, Role, db
from app.utils import hash_password
from datetime import datetime

# 创建认证蓝图
auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    用户登录页面
    
    GET: 显示登录表单
    POST: 处理登录请求
    """
    # 如果用户已登录，重定向到主页
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        # 获取表单数据
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        # 验证输入
        if not username or not password:
            flash('请输入用户名和密码。', 'danger')
            return redirect(url_for('auth.login'))
        
        # 查找用户
        user = User.query.filter_by(username=username).first()
        
        # 验证密码
        if user and user.check_password(password):
            # 检查用户是否激活
            if not user.is_active:
                flash('您的账户已被禁用，请联系管理员。', 'danger')
                return redirect(url_for('auth.login'))
            
            # 更新最后登录时间
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            # 登录用户
            login_user(user, remember=remember)
            
            # 设置会话为永久
            if remember:
                session.permanent = True
            
            flash(f'欢迎回来，{user.username}！', 'success')
            
            # 重定向到请求的页面或主页
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.index'))
        else:
            flash('用户名或密码错误。', 'danger')
            return redirect(url_for('auth.login'))
    
    # GET请求，显示登录页面
    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    用户注册页面
    
    GET: 显示注册表单
    POST: 处理注册请求
    """
    # 如果用户已登录，重定向到主页
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        # 获取表单数据
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # 验证输入
        validation_errors = []
        
        if not username or len(username) < 3:
            validation_errors.append('用户名至少需要3个字符。')
        
        if not email or '@' not in email:
            validation_errors.append('请输入有效的邮箱地址。')
        
        if not password or len(password) < 6:
            validation_errors.append('密码至少需要6个字符。')
        
        if password != confirm_password:
            validation_errors.append('两次输入的密码不一致。')
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            validation_errors.append('用户名已被使用。')
        
        # 检查邮箱是否已存在
        if User.query.filter_by(email=email).first():
            validation_errors.append('邮箱已被注册。')
        
        if validation_errors:
            for error in validation_errors:
                flash(error, 'danger')
            return redirect(url_for('auth.register'))
        
        # 创建新用户
        try:
            new_user = User(
                username=username,
                email=email,
                password_hash=hash_password(password),
                is_active=True
            )
            
            # 分配默认角色（普通用户）
            default_role = Role.query.filter_by(name='user').first()
            if default_role:
                new_user.roles.append(default_role)
            
            db.session.add(new_user)
            db.session.commit()
            
            flash('注册成功！请使用您的凭据登录。', 'success')
            return redirect(url_for('auth.login'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'注册失败：{str(e)}', 'danger')
            return redirect(url_for('auth.register'))
    
    # GET请求，显示注册页面
    return render_template('auth/register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """
    用户登出
    """
    logout_user()
    flash('您已成功登出。', 'info')
    return redirect(url_for('main.index'))


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """
    用户个人资料页面
    
    GET: 显示个人资料
    POST: 更新个人资料
    """
    if request.method == 'POST':
        # 获取表单数据
        email = request.form.get('email', '').strip()
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_new_password = request.form.get('confirm_new_password', '')
        
        # 更新邮箱
        if email and email != current_user.email:
            # 检查邮箱是否已被其他用户使用
            existing_user = User.query.filter_by(email=email).first()
            if existing_user and existing_user.id != current_user.id:
                flash('邮箱已被其他用户使用。', 'danger')
                return redirect(url_for('auth.profile'))
            current_user.email = email
            flash('邮箱已更新。', 'success')
        
        # 更新密码
        if current_password or new_password:
            if not current_user.check_password(current_password):
                flash('当前密码错误。', 'danger')
                return redirect(url_for('auth.profile'))
            
            if not new_password or len(new_password) < 6:
                flash('新密码至少需要6个字符。', 'danger')
                return redirect(url_for('auth.profile'))
            
            if new_password != confirm_new_password:
                flash('两次输入的新密码不一致。', 'danger')
                return redirect(url_for('auth.profile'))
            
            current_user.password_hash = hash_password(new_password)
            flash('密码已更新。', 'success')
        
        # 保存更改
        db.session.commit()
        return redirect(url_for('auth.profile'))
    
    # GET请求，显示个人资料页面
    return render_template('auth/profile.html', user=current_user)


@auth_bp.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    """
    修改密码页面（独立页面）
    """
    if request.method == 'POST':
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_new_password = request.form.get('confirm_new_password', '')
        
        # 验证
        if not current_user.check_password(current_password):
            flash('当前密码错误。', 'danger')
            return redirect(url_for('auth.change_password'))
        
        if not new_password or len(new_password) < 6:
            flash('新密码至少需要6个字符。', 'danger')
            return redirect(url_for('auth.change_password'))
        
        if new_password != confirm_new_password:
            flash('两次输入的新密码不一致。', 'danger')
            return redirect(url_for('auth.change_password'))
        
        # 更新密码
        current_user.password_hash = hash_password(new_password)
        db.session.commit()
        
        flash('密码修改成功！', 'success')
        return redirect(url_for('auth.profile'))
    
    return render_template('auth/change_password.html')

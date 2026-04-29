"""
图像识别与特征提取系统 - 数据模型
包含用户模型、角色模型、权限模型和识别历史模型
"""
from datetime import datetime
from app import db


# 用户-角色关联表（多对多关系）
user_role = db.Table('user_role',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('role_id', db.Integer, db.ForeignKey('role.id'), primary_key=True),
    extend_existing=True
)


class Role(db.Model):
    """
    角色模型
    用于权限分组，定义不同级别的用户权限
    """
    __tablename__ = 'role'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    description = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 与权限的关系
    permissions = db.relationship('Permission', backref='role', lazy='dynamic',
                                   cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Role {self.name}>'
    
    def add_permission(self, permission_name):
        """
        为角色添加权限
        
        Args:
            permission_name: 权限名称
        """
        if not self.has_permission(permission_name):
            perm = Permission(name=permission_name, role_id=self.id)
            db.session.add(perm)
    
    def has_permission(self, permission_name):
        """
        检查角色是否具有某权限
        
        Args:
            permission_name: 权限名称
            
        Returns:
            bool: 是否具有该权限
        """
        return self.permissions.filter_by(name=permission_name).first() is not None


class Permission(db.Model):
    """
    权限模型
    定义具体的功能权限
    """
    __tablename__ = 'permission'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, index=True)
    description = db.Column(db.String(200))
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'), nullable=False)
    
    __table_args__ = (
        db.UniqueConstraint('name', 'role_id', name='_name_role_uc'),
    )
    
    def __repr__(self):
        return f'<Permission {self.name}>'


class User(db.Model):
    """
    用户模型
    存储系统用户信息
    """
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    
    # 用户状态
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    
    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # 与角色的多对多关系
    roles = db.relationship('Role', secondary=user_role,
                            backref=db.backref('users', lazy='dynamic'))
    
    # 与识别历史的关系
    recognition_histories = db.relationship('RecognitionHistory', backref='user', 
                                             lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def set_password(self, password):
        """
        设置用户密码（已弃用，使用app.utils.hash_password）
        
        Args:
            password: 原始密码
        """
        from app.utils import hash_password
        self.password_hash = hash_password(password)
    
    def check_password(self, password):
        """
        验证用户密码
        
        Args:
            password: 输入的密码
            
        Returns:
            bool: 密码是否正确
        """
        from app.utils import verify_password
        return verify_password(self.password_hash, password)
    
    def add_role(self, role):
        """
        为用户添加角色
        
        Args:
            role: Role对象或角色名称
        """
        if isinstance(role, str):
            role = Role.query.filter_by(name=role).first()
        if role and role not in self.roles:
            self.roles.append(role)
    
    def remove_role(self, role):
        """
        移除用户的角色
        
        Args:
            role: Role对象或角色名称
        """
        if isinstance(role, str):
            role = Role.query.filter_by(name=role).first()
        if role and role in self.roles:
            self.roles.remove(role)
    
    def has_role(self, role_name):
        """
        检查用户是否具有某角色
        
        Args:
            role_name: 角色名称
            
        Returns:
            bool: 是否具有该角色
        """
        return any(role.name == role_name for role in self.roles)
    
    def has_permission(self, permission_name):
        """
        检查用户是否具有某权限
        
        Args:
            permission_name: 权限名称
            
        Returns:
            bool: 是否具有该权限
        """
        # 管理员拥有所有权限
        if self.has_role('admin'):
            return True
        
        # 检查用户的所有角色是否包含该权限
        for role in self.roles:
            if role.has_permission(permission_name):
                return True
        return False
    
    # Flask-Login 所需的属性和方法
    @property
    def is_authenticated(self):
        """用户是否已认证"""
        return True
    
    @property
    def is_anonymous(self):
        """是否是匿名用户"""
        return False
    
    def get_id(self):
        """获取用户ID（字符串形式）"""
        return str(self.id)


class RecognitionHistory(db.Model):
    """
    识别历史模型
    存储用户的图像识别记录
    """
    __tablename__ = 'recognition_history'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # 关联用户
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    
    # 图像信息
    original_filename = db.Column(db.String(255), nullable=False)
    saved_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.Integer)  # 文件大小（字节）
    file_type = db.Column(db.String(20))  # 文件类型（如 'image/jpeg'）
    
    # 识别信息
    operation_type = db.Column(db.String(50), nullable=False, index=True)  # 操作类型：detect, face_detect, etc.
    recognition_result = db.Column(db.Text)  # JSON格式的识别结果
    confidence = db.Column(db.Float)  # 置信度（最高的）
    
    # 结果图像路径
    result_image_path = db.Column(db.String(500))  # 标注后的图像路径
    
    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<RecognitionHistory {self.id} - {self.operation_type}>'
    
    def to_dict(self):
        """
        将识别历史转换为字典格式
        
        Returns:
            dict: 包含识别历史信息的字典
        """
        return {
            'id': self.id,
            'user_id': self.user_id,
            'original_filename': self.original_filename,
            'saved_filename': self.saved_filename,
            'file_path': self.file_path,
            'file_size': self.file_size,
            'file_type': self.file_type,
            'operation_type': self.operation_type,
            'recognition_result': self.recognition_result,
            'confidence': self.confidence,
            'result_image_path': self.result_image_path,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

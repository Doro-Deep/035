# 图像识别与特征提取系统

一个功能完整的图像识别与特征提取Web应用，基于Python Flask框架开发，适用于课程作业和学习练习。

## 📋 项目简介

本系统是一个集图像上传、物体识别、人脸检测、特征提取、相似度对比、图像预处理等功能于一体的智能图像识别平台。系统采用分层架构设计，权限分级明确，代码带有详细注释，非常适合作为Python课程作业和学习练习项目。

## ✨ 功能特性

### 核心功能
- **图像上传**：支持JPG、PNG、GIF、BMP、WebP等多种格式，单文件最大16MB
- **物体识别**：基于YOLOv8深度学习模型，支持80+类别的物体检测
- **人脸检测**：支持Haar级联（快速）和DNN深度学习（高精度）两种检测方法
- **特征提取**：提取颜色直方图、LBP纹理、边缘特征等多种图像特征
- **相似度对比**：支持余弦相似度、欧氏距离、直方图交集、皮尔逊相关系数等多种计算方法
- **图像预处理**：支持缩放、裁剪、旋转、亮度对比度调整、模糊/锐化、格式转换等
- **结果标注**：自动在图像上标注识别结果，包括边界框、标签、置信度等
- **批量识别**：支持同时上传和处理多张图片（最多20张）
- **历史记录**：完整的识别历史记录管理，支持查询、筛选和CSV/JSON格式导出

### 权限管理
- **普通用户**：可使用基础识别功能（上传、物体识别、人脸检测、特征提取、相似度对比、历史记录查询）
- **高级用户**：包含普通用户所有功能，额外支持图像预处理、批量识别、历史记录导出
- **系统管理员**：拥有所有功能权限，额外支持用户管理、角色管理、系统配置、查看所有用户记录

## 🛠️ 技术栈

### 后端技术
- **Python 3.8+**：核心编程语言
- **Flask 2.3+**：Web应用框架
- **Flask-SQLAlchemy**：ORM数据库操作
- **Flask-Login**：用户认证管理
- **Flask-Migrate**：数据库迁移
- **Flask-Bcrypt**：密码加密

### 图像处理
- **OpenCV (cv2)**：计算机视觉库
- **Pillow (PIL)**：图像处理库
- **NumPy**：数值计算
- **Ultralytics YOLOv8**：物体检测模型（可选）

### 前端技术
- **Bootstrap 5**：CSS框架
- **Font Awesome 6**：图标库
- **原生JavaScript**：前端交互

### 数据库
- **SQLite**：默认数据库（轻量级，无需额外安装）

## 📦 安装与配置

### 环境要求
- Python 3.8 或更高版本
- pip 包管理器
- 虚拟环境（推荐）

### 安装步骤

#### 1. 克隆或下载项目
```bash
# 如果使用git（可选）
# git clone <项目地址>
# cd 035

# 直接使用已下载的项目文件
cd d:\ai_code\035
```

#### 2. 创建虚拟环境（推荐）
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# 或使用PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

#### 3. 安装依赖包
```bash
# 安装核心依赖
pip install -r requirements.txt
```

**注意**：安装 `ultralytics` 包时会自动安装 PyTorch 等依赖，这可能需要较长时间。如果安装遇到问题，可以：

```bash
# 先安装PyTorch（根据你的CUDA版本选择）
# 参考：https://pytorch.org/get-started/locally/

# CPU版本
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# 然后安装ultralytics
pip install ultralytics
```

如果不安装 `ultralytics`，系统会自动使用**模拟模式**运行，适合学习和调试。

#### 4. 初始化数据库
数据库会在首次运行时自动创建，无需手动操作。

## 🚀 运行系统

### 启动开发服务器
```bash
# 确保虚拟环境已激活
python run.py
```

### 访问系统
启动成功后，在浏览器中访问：

```
http://localhost:5000
```

### 默认账户
系统会自动创建默认管理员账户：

- **用户名**：`admin`
- **密码**：`admin123`

**⚠️ 重要提示**：首次登录后请立即修改默认密码！

## 📖 使用指南

### 1. 用户注册与登录
1. 访问首页点击"注册"按钮
2. 填写用户名、邮箱、密码完成注册
3. 新用户默认分配**普通用户**角色
4. 如需升级权限，请联系管理员

### 2. 图像上传与识别
1. 登录后点击"上传图片"或导航到 `/image/upload`
2. 点击上传区域或拖拽图片到上传区域
3. 支持格式：JPG、PNG、GIF、BMP、WebP
4. 上传成功后，选择识别操作类型：
   - **物体识别**：识别图像中的物体
   - **人脸检测**：检测图像中的人脸
   - **特征提取**：提取图像特征
   - **图像预处理**：缩放、裁剪、旋转等

### 3. 相似度对比
1. 导航到 `/image/compare`
2. 上传两张需要对比的图像
3. 选择相似度计算方法（推荐使用余弦相似度）
4. 查看对比结果和相似度得分

### 4. 批量识别
1. 导航到 `/image/batch`
2. 同时上传多张图片（最多20张）
3. 选择统一的识别操作类型
4. 系统会批量处理并返回所有结果

### 5. 历史记录管理
1. 导航到 `/history`
2. 可以按以下条件筛选记录：
   - 文件名关键词搜索
   - 操作类型筛选
   - 日期范围筛选
3. 支持单个/批量删除
4. 支持导出为CSV或JSON格式

### 6. 管理员功能
以管理员身份登录后，可以：
1. **用户管理**：查看、编辑、删除所有用户
2. **角色管理**：管理用户角色和权限
3. **系统配置**：查看系统配置和目录使用情况
4. **查看所有记录**：查看所有用户的识别历史

## 📁 项目结构

```
035/
├── app/                          # 应用主目录
│   ├── __init__.py              # 应用初始化和工厂函数
│   ├── config.py                # 配置文件
│   ├── models/                   # 数据模型
│   │   └── __init__.py          # 用户、角色、历史记录模型
│   ├── routes/                   # 路由模块
│   │   ├── __init__.py          # 路由初始化
│   │   ├── main.py              # 主页、仪表板路由
│   │   ├── auth.py              # 用户认证路由（登录、注册等）
│   │   ├── image.py             # 图像处理路由（上传、识别等）
│   │   ├── history.py           # 历史记录路由
│   │   └── admin.py             # 管理员路由
│   ├── services/                 # 核心服务模块
│   │   ├── __init__.py          # 服务初始化
│   │   ├── object_detection.py  # 物体识别服务（YOLO）
│   │   ├── face_detection.py    # 人脸检测服务
│   │   ├── feature_extraction.py # 特征提取和相似度对比
│   │   ├── image_processing.py  # 图像预处理服务
│   │   └── image_annotation.py  # 图像标注服务
│   ├── utils/                    # 工具函数
│   │   └── __init__.py          # 密码加密、文件处理、权限检查等
│   └── templates/                # HTML模板
│       ├── base.html            # 基础模板
│       ├── main/                # 主页相关模板
│       │   ├── index.html       # 欢迎页
│       │   ├── dashboard.html   # 用户仪表板
│       │   └── help.html        # 帮助页面
│       ├── auth/                # 认证相关模板
│       │   ├── login.html       # 登录页
│       │   ├── register.html    # 注册页
│       │   └── profile.html     # 个人资料页
│       ├── image/               # 图像处理相关模板
│       │   ├── upload.html      # 上传页
│       │   ├── process.html     # 处理页
│       │   └── result.html      # 结果页
│       ├── history/             # 历史记录相关模板
│       │   ├── list.html        # 记录列表
│       │   └── view.html        # 记录详情
│       └── errors/              # 错误页面
│           ├── 404.html         # 404页面
│           └── 500.html         # 500页面
├── instance/                     # 实例目录（运行时生成）
│   └── app.db                   # SQLite数据库文件
├── uploads/                      # 上传文件目录（运行时生成）
├── results/                      # 结果文件目录（运行时生成）
├── exports/                      # 导出文件目录（运行时生成）
├── logs/                         # 日志目录（运行时生成）
├── requirements.txt             # Python依赖配置
├── run.py                       # 应用入口文件
├── config.py                    # 配置文件
└── README.md                    # 本文档
```

## ⚙️ 配置说明

### 环境变量配置
可以通过设置环境变量来修改系统配置：

| 环境变量 | 说明 | 默认值 |
|---------|------|-------|
| `SECRET_KEY` | Flask密钥（用于会话安全） | 内置默认值 |
| `DATABASE_URL` | 数据库连接URL | SQLite本地文件 |
| `FLASK_ENV` | 运行环境 | `development` |

### 配置文件
主要配置在 `config.py` 中，可以修改：
- `MAX_CONTENT_LENGTH`：最大上传文件大小
- `BATCH_MAX_IMAGES`：批量处理最大图片数
- `SIMILARITY_THRESHOLD`：相似度阈值
- `ALLOWED_EXTENSIONS`：允许的文件扩展名

## 🔧 常见问题

### Q1: 安装ultralytics失败怎么办？
**A**: 如果安装 `ultralytics` 遇到问题，可以：
1. 确保已安装 Visual C++ 构建工具（Windows）
2. 先安装 PyTorch：`pip install torch torchvision torchaudio`
3. 然后安装 ultralytics：`pip install ultralytics`
4. 如果仍然失败，可以不安装，系统会自动使用模拟模式

### Q2: 为什么识别结果是模拟的？
**A**: 系统使用模拟模式的原因：
- 未安装 `ultralytics` 包
- 安装了但模型加载失败
- 这是正常的，适合学习和测试界面使用

### Q3: 如何启用真实的物体识别？
**A**: 安装 `ultralytics` 包后，系统会自动下载 YOLOv8 模型并使用真实识别。首次运行可能需要下载模型文件（约6MB）。

### Q4: 忘记管理员密码怎么办？
**A**: 可以通过以下方式重置：
1. 删除 `instance/app.db` 文件，系统会重新创建默认账户
2. 或在代码中临时添加密码重置路由
3. 或使用数据库管理工具直接修改数据库

### Q5: 支持哪些图片格式？
**A**: 系统支持以下格式：
- JPG / JPEG
- PNG
- GIF
- BMP
- WebP

单张图片最大限制：16MB（可在配置中修改）

### Q6: 如何修改权限分级？
**A**: 权限配置在以下位置：
1. `config.py` 中的 `ROLES_CONFIG` 定义了角色权限
2. `app/models/__init__.py` 中的 `User` 和 `Role` 模型
3. `app/utils/__init__.py` 中的权限检查装饰器

## 📝 课程作业说明

本项目非常适合作为以下课程的作业或课程设计：
- Python程序设计
- Web应用开发
- 计算机视觉
- 数据库应用
- 软件工程

### 可扩展的功能方向
1. **增强识别能力**：集成更多深度学习模型
2. **用户界面优化**：添加更多前端交互效果
3. **性能优化**：添加缓存、异步处理
4. **安全性增强**：添加CSRF保护、输入验证
5. **更多导出格式**：支持Excel、PDF等格式
6. **图像检索**：基于特征的图像检索功能
7. **实时摄像头**：支持摄像头实时识别

## 📄 许可证

本项目仅供学习和教育目的使用。

## 🤝 贡献

欢迎提出问题和改进建议！

---

**开发环境**：Python 3.8+ | Flask 2.3 | Windows/Linux/macOS

**最后更新**：2024年

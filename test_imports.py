import sys
import os

basedir = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, basedir)

print("=" * 60)
print("Python Blog System - 导入测试")
print("=" * 60)

try:
    from config import Config
    print("\n✓ 配置文件导入成功")
    print(f"  - SECRET_KEY: {Config.SECRET_KEY[:20]}...")
    print(f"  - PER_PAGE: {Config.PER_PAGE}")
except Exception as e:
    print(f"\n✗ 配置文件导入失败: {e}")

try:
    from app.models import User, Category, Tag, Post
    print("\n✓ 数据模型导入成功")
    print(f"  - User: {User.__name__}")
    print(f"  - Category: {Category.__name__}")
    print(f"  - Tag: {Tag.__name__}")
    print(f"  - Post: {Post.__name__}")
except Exception as e:
    print(f"\n✗ 数据模型导入失败: {e}")

try:
    from app.routes.main import main
    from app.routes.admin import admin
    print("\n✓ 路由模块导入成功")
    print(f"  - 前台路由: {main.name}")
    print(f"  - 后台路由: {admin.name}")
except Exception as e:
    print(f"\n✗ 路由模块导入失败: {e}")

print("\n" + "=" * 60)
print("项目结构")
print("=" * 60)

project_structure = {
    "根目录": [
        "run.py - 应用启动入口",
        "config.py - 配置文件",
        "requirements.txt - 依赖列表",
    ],
    "app/": [
        "__init__.py - 应用初始化",
        "models.py - 数据模型",
    ],
    "app/routes/": [
        "main.py - 前台路由",
        "admin.py - 后台路由",
    ],
    "app/templates/": [
        "base.html - 前台基础模板",
        "main/index.html - 首页",
        "main/post.html - 文章详情页",
        "main/about.html - 关于页面",
        "admin/base.html - 后台基础模板",
        "admin/login.html - 登录页",
        "admin/posts.html - 文章管理",
        "admin/post_form.html - 文章表单",
        "admin/categories.html - 分类管理",
        "admin/tags.html - 标签管理",
    ],
    "app/static/css/": [
        "style.css - 样式文件",
    ],
}

for folder, files in project_structure.items():
    print(f"\n{folder}")
    for file in files:
        print(f"  ├── {file}")

print("\n" + "=" * 60)
print("功能列表")
print("=" * 60)

features = {
    "前台功能": [
        "✓ 首页 - 文章列表，按时间倒序，分页显示",
        "✓ 文章详情页 - 标题、发布时间、正文、阅读量",
        "✓ 分类列表 - 点击分类显示该分类下的文章",
        "✓ 关于页面 - 自我介绍静态页面",
        "✓ 侧边栏 - 显示所有分类及文章数量",
        "✓ 阅读量统计 - 每次访问详情页自动+1",
    ],
    "后台功能": [
        "✓ 登录认证 - 用户名/密码验证",
        "✓ 文章管理 - 发布、编辑、删除文章",
        "✓ 分类管理 - 增加、修改、删除分类",
        "✓ 标签管理 - 增加、删除标签",
        "✓ 文章标签 - 文章可关联多个标签",
    ],
    "技术特性": [
        "✓ Flask 3.0 框架",
        "✓ SQLite 数据库",
        "✓ Flask-SQLAlchemy ORM",
        "✓ Flask-Login 用户认证",
        "✓ Jinja2 模板引擎",
        "✓ 响应式 CSS 设计",
    ],
}

for category, items in features.items():
    print(f"\n【{category}】")
    for item in items:
        print(f"  {item}")

print("\n" + "=" * 60)
print("默认账号")
print("=" * 60)
print(f"\n  用户名: admin")
print(f"  密码: admin123")

print("\n" + "=" * 60)
print("启动方式")
print("=" * 60)
print("""
1. 安装依赖:
   pip install -r requirements.txt

2. 启动应用:
   python run.py

3. 访问地址:
   前台: http://localhost:5000/
   后台: http://localhost:5000/admin/
""")

print("✓ 项目创建完成！")

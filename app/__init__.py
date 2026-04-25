from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'admin.login'
login_manager.login_message = '请先登录以访问此页面'

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    login_manager.init_app(app)
    
    from app.routes.main import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    from app.routes.admin import admin as admin_blueprint
    app.register_blueprint(admin_blueprint, url_prefix='/admin')
    
    with app.app_context():
        db.create_all()
        from app.models import User, Category, Tag
        if not User.query.first():
            admin = User(username='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            
            default_categories = ['技术', '生活', '随笔', '学习']
            for name in default_categories:
                if not Category.query.filter_by(name=name).first():
                    category = Category(name=name)
                    db.session.add(category)
            
            default_tags = ['Python', 'Flask', 'Web开发', '编程']
            for name in default_tags:
                if not Tag.query.filter_by(name=name).first():
                    tag = Tag(name=name)
                    db.session.add(tag)
            
            db.session.commit()
    
    return app

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
#from flask_wtf.csrf import CSRFProtect
import os
from app.config import config, allowed_file

# 全局扩展实例化（延迟初始化）
db = SQLAlchemy()
login_manager = LoginManager()
# 未登录时的跳转页面
login_manager.login_view = "auth.login"
# 未登录提示信息（英文）
login_manager.login_message = "Please log in to access this page."
# 提示信息类别
login_manager.login_message_category = "info"
migrate = Migrate()
#csrf = CSRFProtect()

def create_app(config_name: str = "default") -> Flask:
    """应用工厂函数：创建并配置Flask应用"""
    app = Flask(__name__)
    # 加载配置
    app.config.from_object(config[config_name])
    # 注册辅助函数到模板
    app.jinja_env.globals.update(allowed_file=allowed_file)

    # 初始化扩展
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    #csrf.init_app(app)

    # 注册蓝图
    from app.routes.main_bp import main_bp
    from app.routes.auth_bp import auth_bp
    from app.routes.user_bp import user_bp
    from app.routes.admin_bp import admin_bp

    app.register_blueprint(main_bp)  # 首页/公共知识，默认前缀/
    app.register_blueprint(auth_bp, url_prefix="/auth")  # 认证路由前缀/auth
    app.register_blueprint(user_bp, url_prefix="/user")  # 个人中心前缀/user
    app.register_blueprint(admin_bp, url_prefix="/admin")  # 管理员前缀/admin

    # 加载用户回调（Flask-Login必需）
    from app.models.user import User
    @login_manager.user_loader
    def load_user(user_id):
        """根据用户ID加载用户"""
        return User.query.get(int(user_id))

    # 创建上传目录（如果不存在）
    with app.app_context():
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
        # 创建数据库表（首次运行时）
        db.create_all()

    return app
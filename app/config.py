import os
from dotenv import load_dotenv

# 加载.env文件中的环境变量
load_dotenv()

class Config:
    """基础配置类"""
    # 密钥（生产环境需替换为随机安全字符串）
    SECRET_KEY = os.getenv("SECRET_KEY", "dev_secret_key_123456")
    # 数据库连接地址
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URI", "sqlite:///jade_culture.db")
    # 关闭SQLAlchemy的修改跟踪（提升性能）
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # 文件上传目录
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static/images")
    # 最大上传文件大小：16MB
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    # 允许的上传文件类型
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False


# 配置映射
config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig
}

# 辅助函数：检查文件扩展名是否允许
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS
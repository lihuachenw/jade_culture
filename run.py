import os
from app import create_app

# 创建应用实例
app = create_app(os.getenv("FLASK_ENV", "default"))

if __name__ == "__main__":
    # 启动应用，监听所有地址，端口5000
    app.run(
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 5000)),
        debug=app.config["DEBUG"]
    )
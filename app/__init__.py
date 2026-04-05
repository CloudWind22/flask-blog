from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from config import Config
from flask_jwt_extended import JWTManager
from app.utils.logger import setup_logger
from flask import send_from_directory

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    setup_logger(app)

    @app.route('/uploads/<filename>')
    def uploaded_file(filename):
        return send_from_directory(Config.UPLOAD_FOLDER, filename)
    
    # 先导入models模块
    from app import models
    
    # 然后导入routes模块
    from app import routes
    
    # 最后注册蓝图
    app.register_blueprint(routes.api_bp)
    
    return app
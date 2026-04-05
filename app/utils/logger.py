import logging
from logging.handlers import RotatingFileHandler
import os

def setup_logger(app):
    #创建log目录
    if not os.path.exists('logs'):
        os.makedirs('logs', exist_ok = True)
    
    #日志文件：按大小轮转
    file_handler = RotatingFileHandler(
        'logs/app.log',
        maxBytes = 10240,
        backupCount = 10
    )

    #日志格式
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
    )

    file_handler.setFormatter(formatter)

    file_handler.setLevel(logging.INFO)

    #绑定到Flask App
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)

    app.logger.info("Logger initialized")
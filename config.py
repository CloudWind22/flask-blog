import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'A STRING HARD TO GUESS'
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:whl8418@localhost:3306/trydb'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
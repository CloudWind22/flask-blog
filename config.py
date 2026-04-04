import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'A STRING HARD TO GUESS'
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:whl8418@localhost:3306/trydb'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = 'a_very_long_secure_random_string_32_chars_minimum!!!'
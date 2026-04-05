from datetime import datetime
from app import db

#用户表
class User(db.Model):
    #设置表名
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key = True)
    username = db.Column(db.String(64), unique = True, index = True, nullable = False)
    email = db.Column(db.String(128), unique = True, nullable = False)
    password_hash = db.Column(db.String(512), nullable = False)
    create_at = db.Column(db.DateTime, default = datetime.utcnow)
    avatar = db.Column(db.String(256), nullable = True)

    def set_password(self, password):
        """将密码加密保存"""
        from werkzeug.security import generate_password_hash
        self.password_hash = generate_password_hash(password)#不能以明文形式保存密码，数据库中存hash

    def check_password(self, password):
        """验证密码是否正确"""
        from werkzeug.security import check_password_hash
        return check_password_hash(self.password_hash, password)#比较hash
    
    def __repr__(self):
        return f"<User {self.username}>"

#博客文章表
class Article(db.Model):
    __tablename__ = 'articles'
    id = db.Column(db.Integer, primary_key = True)
    title = db.Column(db.String(128), nullable = False)
    content = db.Column(db.Text, nullable = False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable = False)
    create_at = db.Column(db.DateTime, default = datetime.utcnow)
    #建立作者关系，方便通过文章获取作者信息
    author = db.relationship('User', backref = db.backref("articles", lazy = True))

    image = db.Column(db.String(256), nullable = True)

    def __repr__(self):
        return f"<Article {self.title}>"
    
#评论系统
class Comment(db.Model):
    __tablename__ = 'comments'
    id = db.Column(db.Integer, primary_key = True)
    content = db.Column(db.Text, nullable = False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable = False)
    article_id = db.Column(db.Integer, db.ForeignKey('articles.id'), nullable = False)
    create_at = db.Column(db.DateTime, default = datetime.utcnow)

    author = db.relationship('User', backref = db.backref("comments", lazy = True))
    article = db.relationship('Article', backref = db.backref('comments', lazy = True))

    image = db.Column(db.String(256), nullable = True)

#点赞系统
class Like(db.Model):
    __tablename__ = 'likes'
    id = db.Column(db.Integer, primary_key = True)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable = False)
    article_id = db.Column(db.Integer, db.ForeignKey('articles.id'), nullable = False)

    author = db.relationship('User', backref = db.backref('likes', lazy = True))
    article = db.relationship('Article', backref = db.backref('likes', lazy = True))
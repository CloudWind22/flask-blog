from flask import request, Blueprint
from functools import wraps
from app import db
from app.models import User, Article, Comment, Like
from flask import jsonify
from sqlalchemy import or_
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from flask import current_app as app
from sqlalchemy import func
import traceback
from config import Config
from werkzeug.utils import secure_filename
import uuid
import os

api_bp = Blueprint('api', __name__, url_prefix = '/api')


#验证当前账户是否为文章作者
def check_article_permission(article):
    user_id = get_jwt_identity()
    return article.author.id == user_id

#校验图像格式
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

#配置路由
#全局请求日志
@api_bp.before_request
def log_request():
    app.logger.info(
        f"{request.method} {request.path} | IP: {request.remote_addr}"
    )

#注册账号
@api_bp.route('/users', methods = ['POST'])
def register():
    data = request.json
    #1.检查必填字段
    if not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({"error": "Missing required fields"}), 400
    
    #2.检查用户名或邮箱是否已存在
    existing_user = User.query.filter(or_(User.username == data['username'], User.email == data['email'])
                                      ).first()
    if existing_user:
        return jsonify({"error": "username or email already existed"}), 400
    
    #3.创建新用户
    new_user = User(
        username = data.get('username'),
        email = data.get('email'),
    )
    new_user.set_password(data.get('password'))
    db.session.add(new_user)
    db.session.commit()

    #4.返回成功信息+用户信息
    return jsonify({"message": "Account created successfully",
                   "user":{
                       "id": new_user.id,
                       "username": new_user.username,
                       "email": new_user.email
                   }
                   }), 201

#登录账号
@api_bp.route('/sessions', methods = ['POST'])
def login():
    data = request.json
    #1.检查必填字段
    if not data.get('email') or not data.get('password'):
        app.logger.warning('Login failed missing fileds')
        return jsonify({"error": "Missing required fields"}), 400
    
    #2.查找用户并验证密码
    user = User.query.filter_by(email = data.get('email')).first()

    if user and user.check_password(data.get('password')):
        app.logger.info(f'User login success, {user.id}')
        access_token = create_access_token(identity = str(user.id))
        return jsonify({"message": f"Welcome back, {user.username}",
                        "access_token": access_token,
                        "user":{
                            "id": user.id,
                            "username": user.username,
                            "email": user.email,
                            "avatar": user.avatar,
                            "create_at": user.create_at.isoformat()
                        }}), 200
    else:
        app.logger.warning(f"Login failed: {data.get('email')}")
        return jsonify({"error": "Invalid email or password"}), 401

#个人主页
@api_bp.route('/users/me', methods = ['GET'])
@jwt_required()
def get_current_user():
    user_id = int(get_jwt_identity())
    if not user_id:
        return jsonify({"error": "Unauthorized"}), 401

    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    articles_count = Article.query.filter_by(author_id = user_id).count()
    liked_count = db.session.query(func.count(Like.id)) \
    .join(Article, Like.article_id == Article.id) \
    .filter(Article.author_id == user_id) \
    .scalar()
    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "avatar": user.avatar,
        "create_at": user.create_at.isoformat(),
        "articles_count": articles_count,
        "liked_count": liked_count
    }), 200

#个人主页上传头像（可扩展改名、改头像、改信息）
@api_bp.route('/users/me/avatar', methods = ['POST'])
@jwt_required()
def upload_avatar():
    if 'avatar' not in request.files:
        return jsonify({'error': "No file part"}), 404
    file = request.files['avatar']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}" #避免重名
        file.save(os.path.join(Config.UPLOAD_FOLDER, unique_filename))

        #修改头像并保存到数据库
        user = User.query.get(int(get_jwt_identity()))
        user.avatar = unique_filename
        db.session.commit()
        return jsonify({"message": "Avatar uploaded", "avatar": unique_filename}), 201
    else:
        return jsonify({"error": "File type not allowed"}), 400


    
@api_bp.route('/sessions', methods = ['DELETE'])
def logout():
    return jsonify({"message": "Logged out successfully"}), 200

#路由设计：创建文章
@api_bp.route('/articles', methods = ['POST'])
@jwt_required()
def create_article_api():
    
    user_id = int(get_jwt_identity())
    title = request.form.get('title')
    content = request.form.get('content')

    if not title or not content:
        app.logger.warning(f'User {user_id} create article failed: missing fields')
        return jsonify({"error": "Title and content are required!"}), 400
    
    image_file = request.files.get('image')
    image_filename = None
    if image_file and allowed_file(image_file.filename):
        filename = secure_filename(image_file.filename)
        image_filename = f"{uuid.uuid4().hex}_{filename}"
        image_file.save(os.path.join(Config.UPLOAD_FOLDER, image_filename))
    article = Article(
        title = title,
        content = content,
        author_id = user_id,
        image = image_filename
    )
    db.session.add(article)
    db.session.commit()
    app.logger.info(f'User {user_id} created article {article.id}')
    return jsonify({"message": "Article created!", "id": article.id, "image": image_filename}), 201

#路由设计：文章列表
@api_bp.route('/articles', methods = ['GET'])
@jwt_required()
def get_articles():

    # print("==== DEBUG START ====")
    # print("Headers:", request.headers)
    # print("Args:", request.args)
    # print("JSON:", request.get_json(silent=True))
    # print("==== DEBUG END ====")


    page = request.args.get('page', 1, type = int) #获取页码，默认为1
    per_page = request.args.get('per_page', 5, type = int) #每页显示文章数
    pagination = Article.query.order_by(Article.create_at.desc()).paginate(page = page, per_page = per_page)
    articles = pagination.items
    
    #构造返回Json
    data = {
        "articles":[
            {
                "id": a.id,
                "title": a.title,
                "content": a.content,
                "author": a.author.username,
                "author_avatar": a.author.avatar,
                "create_at": a.create_at.isoformat()
            }
            for a in articles
        ],
        "pagination":{
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total_pages": pagination.pages,
            "total_items": pagination.total,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev
        }    
    }
    return jsonify(data), 200

#文章详情
@api_bp.route('/articles/<int:article_id>', methods = ['GET'])
@jwt_required()
def get_article(article_id):
    user_id = int(get_jwt_identity())
    article = Article.query.get_or_404(article_id)
    
    #校验当前用户是否对该文章点赞
    like = Like.query.filter_by(
        article_id = article.id,
        author_id = user_id
        ).first()
    
    #获取改文章点赞量
    like_count = Like.query.filter_by(article_id = article.id).count()

    #分页显示评论
    page = request.args.get('page', 1, type = int)
    per_page = request.args.get('per_page', 20, type = int)
    pagination = Comment.query.filter_by(article_id = article.id).order_by(Comment.create_at.desc()).paginate(page = page, per_page = per_page)
    data = {
        "id": article.id,
        "title": article.title,
        "content": article.content,
        "author": article.author.username, 
        "author_avatar": article.author.avatar,
        "create_at": article.create_at.isoformat(),
        "like_count": like_count,
        "is_liked": True if like else False,
        "comments":[
            {
                "id": comment.id,
                "content": comment.content,
                "author": comment.author.username,
                "author_avatar": comment.author.avatar,
                "create_at": comment.create_at.isoformat(),
                "image": comment.image
        }
        for comment in pagination.items
        ],
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total_pages": pagination.pages,
            "total_items": pagination.total,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev
        }
        }
    return jsonify(data), 200
    

#编辑文章
@api_bp.route('/articles/<int:article_id>', methods = ['PUT'])
@jwt_required()
def edit_article(article_id):
    article = Article.query.get_or_404(article_id)
    #验证用户权限
    if not check_article_permission(article):
        return jsonify({"error": "Forbidden"}), 403
    
    data = request.json

    article.title = data.get('title', article.title)
    article.content = data.get('content', article.content)

    db.session.commit()
    return jsonify({"message": "Article updated"}), 200

#删除文章
@api_bp.route('/articles/<int:article_id>', methods = ['DELETE'])
@jwt_required()
def delete_article(article_id):
    article = Article.query.get_or_404(article_id)

    #验证用户权限
    if not check_article_permission(article):
        return jsonify({"error": "Forbidden"}), 403

    db.session.delete(article)
    db.session.commit()
    return jsonify({"message": "Article deleted"}), 204

#评论文章
@api_bp.route('/articles/<int:article_id>/comments', methods = ['POST'])
@jwt_required()
def post_comment(article_id):
    user_id = get_jwt_identity()
    content = request.form.get('content')

    app.logger.info(f'User {user_id} trying to comment article {article_id}')
    
    if not content:
        app.logger.warning(f'Comment missing content')
        return jsonify({"error": "Empty text"}), 400
    
    image_file = request.files.get('image')
    image_filename = None
    if image_file and allowed_file(image_file.filename):
        filename = secure_filename(image_file.filename)
        image_filename = f"{uuid.uuid4().hex}_{filename}"
        image_file.save(os.path.join(Config.UPLOAD_FOLDER, image_filename))

    comment = Comment(
        content = content,
        author_id = int(get_jwt_identity()),
        article_id = article_id,
        image = image_filename
    )
    
    db.session.add(comment)
    db.session.commit()
    app.logger.info(f'User {user_id} commented article {article_id}')

    return jsonify({
        "message": "Comment posted",
        "comment": {
            "id": comment.id,
            "content": comment.content,
            "author": comment.author.username,
            "author_avatar": comment.author.avatar,
            "article_id": comment.article_id,
            "create_at": comment.create_at.isoformat()
        }
    }), 201

#点赞文章
@api_bp.route('/articles/<int:article_id>/likes', methods = ['POST'])
@jwt_required()
def like_article(article_id):
    user_id = int(get_jwt_identity())
    article = Article.query.get_or_404(article_id)
    app.logger.info(f'User {user_id} trying to like article {article_id}')
    existing_like = Like.query.filter_by(author_id = user_id, article_id = article.id).first()
    if existing_like:
        app.logger.warning(f'User {user_id} already liked article {article_id}')
        return jsonify({"error": "Already liked"}), 400
    new_like = Like(
        author_id = user_id,
        article_id = article.id
    )
    db.session.add(new_like)
    db.session.commit()
    app.logger.info(f'User {user_id} liked article {article_id}')
    return jsonify({"message": "Liked",
                    #点赞是行为，不是资源查询，前段只关心是否点赞成功
                    # "like":{
                    #         "author": new_like.author.username,
                    #         "article_id": new_like.article_id,
                    #         "create_at": new_like.create_at
                    }), 201

#取消点赞
@api_bp.route('/articles/<int:article_id>/likes', methods = ['DELETE'])
@jwt_required()
def delete_like(article_id):
    user_id = int(get_jwt_identity())
    like = Like.query.filter_by(author_id = user_id, article_id = article_id).first()
    if not like:
        return jsonify({"error": "Not found"}), 404
    db.session.delete(like)
    db.session.commit()

    return jsonify({"message": "Unliked"}), 204


@api_bp.errorhandler(404)
def page_not_found(e):
    return jsonify({"error": "Not found"}), 404

@api_bp.errorhandler(500)
def internal_server_error(e):
    return jsonify({"error": "Internal Server Error"}), 500

@api_bp.errorhandler(Exception)
def handle_exception(e):
    app.logger.error(f'Unhandled Exception: {str(e)}')
    app.logger.error(traceback.format_exc())

    return jsonify({"error": "Internal Server Error"}), 500
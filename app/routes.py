from flask import render_template, url_for, session, flash, redirect, request
from functools import wraps
from app import app, db
from app.forms import RegistrationForm, LoginForm, ArticleForm, CommentForm
from app.models import User, Article, Comment, Like
from flask import request, jsonify

#登录装饰器
def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first!', 'warning')
            return redirect(url_for('login'))
        return func(*args, **kwargs)
    return wrapper

#验证当前账户是否为文章作者
def check_article_permission(article):
    user_id = session.get('user_id')
    if article.author.id != user_id:
        flash("You don't have permission to do this!", 'danger')
        return False
    return True

#配置路由
@app.route('/register', methods = ['GET', 'POST'])
def register():
    #表单实例化
    form = RegistrationForm()
    #用户提交表单后验证数据
    if form.validate_on_submit():
        #检查账号是否已经存在
        existing_user = User.query.filter(
            (User.username == form.username.data) | (User.email == form.email.data)
        ).first()
        if existing_user:
            flash("Username or email already exists!", 'danger')
            return redirect(url_for('register'))
        
        #创建新用户（注册过程，将数据提交到数据库）
        new_user = User(username = form.username.data, email = form.email.data)
        new_user.set_password(form.password.data)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration Successful! Please log in!', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form = form)

    
@app.route('/login', methods = ['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        #根据邮箱查找用户
        user = User.query.filter(User.email == form.email.data).first()
        if user and user.check_password(form.password.data):
            #登陆成功，将用户ID存入session
            session['user_id'] = user.id
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('index'))
        else:
            #登录失败
            flash('Invalid email or password. Please try again.', 'danger')
            return redirect(url_for('login'))
    
    return render_template('login.html', form = form)

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('You have been logged out!', 'info')
    return redirect(url_for('login'))

@app.route('/index')
@login_required
def index():
    user_id = session.get('user_id')
    user = User.query.get(user_id)
    return render_template('index.html', user = user)

#路由设计：创建文章
@app.route('/create', methods = ['GET', 'POST'])
@login_required
def create_article():
    form = ArticleForm()
    if form.validate_on_submit():
        user_id = session.get('user_id')
        new_article = Article(
            title = form.title.data,
            content = form.content.data,
            author_id = user_id
        )
        db.session.add(new_article)
        db.session.commit()
        flash('Article created successfully!', 'success')
        return redirect(url_for('article_list'))
    return render_template('create_article.html', form = form)

#路由设计：文章列表
@app.route('/articles')
@login_required
def article_list():
    page = request.args.get('page', 1, type = int) #获取页码，默认为1
    per_page = 5 #每页显示文章数
    pagination = Article.query.order_by(Article.create_at.desc()).paginate(page = page, per_page = per_page)
    articles = pagination.items
    return render_template('article_list.html', articles = articles, pagination = pagination)

#文章详情
@app.route('/articles/<int:article_id>')
@login_required
def article_detail(article_id):
    article = Article.query.get_or_404(article_id)
    return render_template('article_detail.html', article = article)

#编辑文章
@app.route('/articles/<int:article_id>/edit', methods = ['GET', 'POST'])
@login_required
def edit_article(article_id):
    article = Article.query.get_or_404(article_id)
    #验证用户权限
    if not check_article_permission(article):
        return redirect(url_for('article_list'))
    
    form = ArticleForm()

    #GET请求，回显原数据
    if request.method == 'GET':
        form.title.data = article.title
        form.content.data = article.content
    
    #POST提交
    if form.validate_on_submit():
        article.title = form.title.data
        article.content = form.content.data

        db.session.commit()
        flash('Article updated successfully!', 'success')
        return redirect(url_for('article_detail', article_id = article.id))
    return render_template('edit_article.html', form = form, article = article)

#删除文章
@app.route('/articles/<int:article_id>/delete', methods = ['GET', 'POST'])
@login_required
def delete_article(article_id):
    article = Article.query.get_or_404(article_id)

    #验证用户权限
    if not check_article_permission(article):
        return redirect(url_for('article_list'))

    db.session.delete(article)
    db.session.commit()
    flash("Article deleted successfully!", 'success')
    return redirect(url_for('article_list'))

#评论文章
@app.route('/articles/<int:article_id>/comment', methods = ['GET', 'POST'])
@login_required
def post_comment(article_id):
    article = Article.query.get_or_404(article_id)
    form = CommentForm()
    if form.validate_on_submit():
        comment = Comment(
            content = form.content.data,
            author_id = session.get('user_id'),
            article_id = article.id
        )
        db.session.add(comment)
        db.session.commit()
        flash('Comment posted', 'success')
        return redirect(url_for('article_list'))
    return render_template('post_comment.html', form = form, article = article)

#点赞文章
@app.route('/articles/<int:article_id>/like', methods = ['POST'])
@login_required
def like_article(article_id):
    user_id = session.get('user_id')
    like = Like.query.filter_by(author_id = user_id, article_id = article_id).first()
    article = Article.query.get_or_404(article_id)
    if like:
        db.session.delete(like)
        db.session.commit()
        flash("Unliked", 'info')
    else:
        new_like = Like(
            author_id = user_id,
            article_id = article.id
        )
        db.session.add(new_like)
        db.session.commit()
        flash('Liked', 'success')
    return redirect(url_for('article_detail', article_id = article.id))


@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500
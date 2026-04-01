from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, EmailField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, EqualTo

#设置注册表单(用户填写注册信息)
class RegistrationForm(FlaskForm):
    username = StringField('Please enter your name:', validators = [DataRequired(), 
                                                                    Length(min = 1, max = 10)])
    email = EmailField('Please enter your eamil:', validators = [DataRequired(), Email()])
    password = PasswordField('Please set password:', validators = [DataRequired(), 
                                                                   Length(min = 6, max = 10)])
    confirm_password = PasswordField('Please enter your password again:', 
                                      validators = [DataRequired(),
                                      EqualTo('password',
                                               message = "The password must be the same!")])
    submit = SubmitField('Submit')

#设置登录表单（用户填写登录账号（邮箱）与密码）
class LoginForm(FlaskForm):
    email = EmailField('Please enter your email:', validators = [DataRequired(), Email()])
    password = PasswordField('Please enter your password', validators = [DataRequired(),
                                                                          Length(min = 6, max = 10)])
    submit = SubmitField('Submit')

#创建博客文章表单
class ArticleForm(FlaskForm):
    title = StringField("Title", validators = [DataRequired(), Length(min = 3, max = 20)])
    content = TextAreaField("Content", validators = [DataRequired()])
    submit = SubmitField('Submit')

#创建文章评论表单
class CommentForm(FlaskForm):
    content = TextAreaField("Content", validators = [DataRequired(), Length(min = 5)])
    submit = SubmitField('Submit')
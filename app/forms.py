from datetime import date
import os
from urllib.parse import urlparse

import re

from flask_wtf import FlaskForm
from wtforms import BooleanField, DateField, IntegerField, PasswordField, StringField, TextAreaField, FileField
from wtforms.validators import DataRequired, Optional, URL, ValidationError, Length, EqualTo


def validate_rich_text(form, field):
    content = (field.data or '').strip()
    print('[validate_rich_text] incoming length:', len(content))
    if not content:
        raise ValidationError("正文不能为空")

    text_only = re.sub(r'<style[\s\S]*?>[\s\S]*?<\/style>', '', content, flags=re.IGNORECASE)
    text_only = re.sub(r'<script[\s\S]*?>[\s\S]*?<\/script>', '', text_only, flags=re.IGNORECASE)
    text_only = re.sub(r'&nbsp;', ' ', text_only, flags=re.IGNORECASE)
    text_only = re.sub(r'<[^>]+>', '', text_only)

    if text_only.strip():
        return

    if re.search(r'<(img|video|iframe|table|figure|embed|object|svg)\b', content, flags=re.IGNORECASE):
        return

    raise ValidationError("正文不能为空")


def validate_image_path(form, field):
    """验证图片路径，支持URL和本地路径"""
    if not field.data or field.data.strip() == "":
        return
    
    image_path = field.data.strip()
    print(f"验证图片路径: {image_path}")  # 调试信息
    
    # 如果是URL，验证URL格式
    if image_path.startswith(('http://', 'https://')):
        try:
            result = urlparse(image_path)
            if not all([result.scheme, result.netloc]):
                raise ValidationError("请输入有效的URL链接")
        except Exception:
            raise ValidationError("请输入有效的URL链接")
    
    # 如果是本地路径，验证文件扩展名
    else:
        # 检查是否是有效的路径格式
        valid_path_patterns = [
            image_path.startswith('/'),  # 绝对路径
            image_path.startswith('static/'),  # static相对路径
            image_path.startswith('./'),  # 当前目录相对路径
            image_path.startswith('../'),  # 上级目录相对路径
            '\\' in image_path,  # Windows路径
            '/' in image_path,  # Unix路径
            image_path.startswith('uploads/'),  # uploads目录
        ]
        
        if not any(valid_path_patterns):
            # 如果不是路径格式，检查是否只是文件名
            if not os.path.splitext(image_path)[1]:
                raise ValidationError("请输入有效的图片路径或URL")
        
        # 检查文件扩展名
        allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg', '.bmp'}
        ext = os.path.splitext(image_path)[1].lower()
        
        # 如果没有扩展名，尝试从路径中提取
        if not ext:
            # 从路径中提取文件名
            filename = os.path.basename(image_path)
            ext = os.path.splitext(filename)[1].lower()
            print(f"从路径提取扩展名: {filename} -> {ext}")  # 调试信息
        
        print(f"最终扩展名: {ext}, 允许的扩展名: {allowed_extensions}")  # 调试信息
        
        if ext and ext not in allowed_extensions:
            raise ValidationError("只支持 JPG、PNG、GIF、WebP、SVG、BMP 格式的图片")


class AdminLoginForm(FlaskForm):
    username = StringField("用户名", validators=[DataRequired(message="请输入用户名")])
    password = PasswordField("密码", validators=[DataRequired(message="请输入密码")])
    remember = BooleanField("记住登录")


class ArticleForm(FlaskForm):
    title = StringField("标题", validators=[DataRequired()])
    summary = TextAreaField("摘要", validators=[DataRequired()])
    body = TextAreaField("正文", validators=[validate_rich_text])
    category = StringField("分类", validators=[DataRequired()])
    tags = StringField("标签", description="多个标签使用逗号分隔")
    banner_image = StringField("封面图片", validators=[Optional(), validate_image_path], 
                             description="支持URL链接或本地图片路径，如：/images/banner.jpg")
    author = StringField("作者", validators=[Optional()])
    published_on = DateField("发布日期", default=date.today, validators=[DataRequired()])
    views = IntegerField("浏览量", default=0, validators=[Optional()])
    is_featured = BooleanField("首页轮播")
    is_hot = BooleanField("热门推荐")


class FrontierForm(FlaskForm):
    title = StringField("标题", validators=[DataRequired()])
    source = StringField("来源", validators=[DataRequired()])
    summary = TextAreaField("摘要", validators=[DataRequired()])
    content = TextAreaField("正文", validators=[DataRequired()])
    cover_image = StringField("封面图片", validators=[Optional(), validate_image_path], 
                           description="支持URL链接或本地图片路径")
    reference_link = StringField("参考链接", validators=[Optional(), URL()])
    published_on = DateField("发布日期", default=date.today, validators=[DataRequired()])


class VideoForm(FlaskForm):
    title = StringField("标题", validators=[DataRequired()])
    platform = StringField("来源平台", validators=[DataRequired()])
    url = StringField("视频链接", validators=[DataRequired(), URL()])
    description = TextAreaField("简介", validators=[DataRequired()])
    cover_image = StringField("封面图片", validators=[Optional(), validate_image_path], 
                           description="支持URL链接或本地图片路径")
    duration = StringField("时长", validators=[Optional()])
    published_on = DateField("发布日期", default=date.today, validators=[DataRequired()])


class AIApplicationForm(FlaskForm):
    name = StringField("名称", validators=[DataRequired()])
    category = StringField("类别", validators=[DataRequired()])
    description = TextAreaField("简介", validators=[DataRequired()])
    website = StringField("官网链接", validators=[DataRequired(), URL()])
    logo = StringField("Logo地址", validators=[Optional(), validate_image_path], 
                      description="支持URL链接或本地图片路径，如：/static/images/logo.png")


class SiteStatForm(FlaskForm):
    metric = StringField("指标名称", validators=[DataRequired()])
    value = IntegerField("数值", validators=[DataRequired()])
    description = TextAreaField("说明", validators=[Optional()])


class CommunityQAForm(FlaskForm):
    question = StringField("问题", validators=[DataRequired()])
    answer = TextAreaField("回答", validators=[DataRequired()])
    category = StringField("分类", validators=[DataRequired()])


class PartnerForm(FlaskForm):
    name = StringField("单位名称", validators=[DataRequired()])
    contact = StringField("合作说明", validators=[Optional()])
    email = StringField("邮箱", validators=[Optional()])


class PortalLoginForm(FlaskForm):
    email = StringField("邮箱", validators=[DataRequired()])
    password = PasswordField("密码", validators=[DataRequired()])


class PortalRegisterForm(FlaskForm):
    username = StringField("用户名", validators=[DataRequired()])
    email = StringField("邮箱", validators=[DataRequired()])
    password = PasswordField("密码", validators=[DataRequired()])
    confirm_password = PasswordField("确认密码", validators=[DataRequired()])


class LogoUploadForm(FlaskForm):
    logo_file = FileField("选择 Logo", validators=[DataRequired(message="请选择需要上传的文件")])


class SiteToggleForm(FlaskForm):
    show_practice = BooleanField("显示实践板块")
    show_ai_apps = BooleanField("显示AI应用")
    show_videos = BooleanField("显示视频资源")
    show_frontiers = BooleanField("显示科技前沿")
    show_community = BooleanField("显示社区问答")
    show_about = BooleanField("显示关于我们")


class AboutContentForm(FlaskForm):
    title = StringField("标题", validators=[DataRequired()])
    content = TextAreaField("内容", validators=[DataRequired()])
    section = StringField("板块", validators=[DataRequired()])


class AdminPasswordChangeForm(FlaskForm):
    current_password = PasswordField("当前密码", validators=[DataRequired(message="请输入当前密码")])
    new_password = PasswordField(
        "新密码",
        validators=[
            DataRequired(message="请输入新密码"),
            Length(min=6, message="新密码长度不能少于6位"),
        ],
    )
    confirm_password = PasswordField(
        "确认新密码",
        validators=[
            DataRequired(message="请再次输入新密码"),
            EqualTo("new_password", message="两次输入的新密码不一致"),
        ],
    )

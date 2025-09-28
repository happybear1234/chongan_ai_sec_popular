
import os
import uuid

from flask import current_app, flash, jsonify, redirect, render_template, request, session, url_for
from sqlalchemy import func
from werkzeug.utils import secure_filename

from ...extensions import csrf, db
from ...forms import (
    AIApplicationForm,
    AdminLoginForm,
    AdminPasswordChangeForm,
    ArticleForm,
    CommunityQAForm,
    FrontierForm,
    LogoUploadForm,
    PartnerForm,
    SiteStatForm,
    SiteToggleForm,
    VideoForm,
    AboutContentForm,
)
from ...models import (
    AIApplication,
    AboutContent,
    AdminUser,
    Article,
    Comment,
    CommunityQA,
    Frontier,
    Partner,
    SiteSetting,
    SiteStat,
    User,
    Video,
)

from . import bp


EXEMPT_ENDPOINTS = {"admin.login", "admin.logout"}


def _is_authenticated() -> bool:
    return bool(session.get("admin_user_id"))


def _get_setting(key: str, default: str = "") -> str:
    setting = SiteSetting.query.filter_by(key=key).first()
    return setting.value if setting else default


def _get_setting_bool(key: str, default: bool = True) -> bool:
    value = _get_setting(key, "1" if default else "0")
    return value == "1"


def _set_setting(key: str, value: str) -> None:
    setting = SiteSetting.query.filter_by(key=key).first()
    if not setting:
        setting = SiteSetting(key=key)
        db.session.add(setting)
    setting.value = value


def _allowed_file(filename: str) -> bool:
    """检查文件是否为允许的图片格式"""
    allowed = {"png", "jpg", "jpeg", "gif", "webp", "svg", "bmp"}
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed


def _normalize_media_path(value: str | None) -> str:
    if not value:
        return ""

    cleaned = value.strip().replace("\\", "/")
    if not cleaned:
        return ""

    if cleaned.startswith(("http://", "https://")):
        return cleaned

    if "static/uploads/" in cleaned:
        cleaned = cleaned.split("static/uploads/", 1)[1]
        return f"uploads/{cleaned.lstrip('/')}"

    if cleaned.startswith("/uploads/"):
        return f"uploads/{cleaned.split('/uploads/', 1)[1]}"

    if cleaned.startswith("uploads/"):
        return f"uploads/{cleaned.split('uploads/', 1)[1]}"

    if cleaned.startswith("/static/"):
        return cleaned

    if cleaned.startswith("static/"):
        return f"/{cleaned}"

    if cleaned.startswith("./"):
        cleaned = cleaned.lstrip("./")
        if cleaned.startswith("static/"):
            return f"/{cleaned}"
        if cleaned.startswith("uploads/"):
            return f"uploads/{cleaned.split('uploads/', 1)[1]}"

    return cleaned


@bp.before_request
def require_login():
    if request.endpoint in EXEMPT_ENDPOINTS:
        return
    if not _is_authenticated():
        return redirect(url_for("admin.login", next=request.url))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if _is_authenticated():
        return redirect(url_for("admin.dashboard"))

    form = AdminLoginForm()
    if form.validate_on_submit():
        username = form.username.data.strip()
        admin = AdminUser.query.filter_by(username=username).first()
        if admin and admin.check_password(form.password.data):
            session["admin_user_id"] = admin.id
            session.permanent = bool(form.remember.data)
            flash("登录成功，欢迎回来。", "success")
            next_url = request.args.get("next")
            return redirect(next_url or url_for("admin.dashboard"))
        flash("用户名或密码不正确。", "danger")
    return render_template("admin/login.html", form=form)


@bp.route("/logout")
def logout():
    session.pop("admin_user_id", None)
    flash("已退出登录。", "info")
    return redirect(url_for("admin.login"))


@bp.route("/")
@bp.route("/dashboard")
def dashboard():
    from sqlalchemy import func
    
    # Calculate total view counts
    total_views = db.session.query(func.sum(Article.views)).scalar() or 0
    metrics = [
        {"label": "文章总数", "value": Article.query.count()},
        {"label": "前沿动态", "value": Frontier.query.count()},
        {"label": "视频资源", "value": Video.query.count()},
        {"label": "总浏览次数", "value": total_views},
    ]

    top_articles = (
        Article.query.order_by(Article.views.desc(), Article.published_on.desc()).limit(5).all()
    )
    latest_comments = Comment.query.order_by(Comment.created_at.desc()).limit(8).all()
    stats = SiteStat.query.order_by(SiteStat.id).all()

    return render_template(
        "admin/dashboard.html",
        metrics=metrics,
        top_articles=top_articles,
        latest_comments=latest_comments,
        stats=stats,
    )


@bp.route("/articles")
def articles():
    articles = Article.query.order_by(Article.published_on.desc()).all()
    return render_template("admin/articles.html", articles=articles)


@bp.route("/articles/new", methods=["GET", "POST"])
@bp.route("/articles/<int:article_id>/edit", methods=["GET", "POST"])
def article_form(article_id=None):
    article = Article.query.get_or_404(article_id) if article_id else None
    if request.method == "POST":
        form = ArticleForm(formdata=request.form, obj=article)
        raw_body = request.form.get("body_html") or request.form.get("body", "")
        form.body.raw_data = [raw_body]
        form.body.data = raw_body
        print("[ArticleForm] formdata keys:", list(request.form.keys()))
        print("[ArticleForm] body_html length:", len((request.form.get("body_html") or "").strip()))
        print("[ArticleForm] body length:", len(raw_body.strip()))
    else:
        form = ArticleForm(obj=article)
    if article and request.method == "GET":
        form.tags.data = article.tags
    if form.validate_on_submit():
        target = article or Article()
        form.populate_obj(target)
        target.tags = form.tags.data or ""
        target.banner_image = form.banner_image.data or ""
        target.author = form.author.data or target.author
        target.views = form.views.data or 0
        if not article:
            db.session.add(target)
        db.session.commit()
        flash("文章已保存。", "success")
        return redirect(url_for("admin.articles"))
    return render_template("admin/article_form.html", form=form, article=article)


@bp.route("/articles/<int:article_id>/delete", methods=["POST"])
def article_delete(article_id):
    article = Article.query.get_or_404(article_id)
    db.session.delete(article)
    db.session.commit()
    flash("文章已删除。", "info")
    return redirect(url_for("admin.articles"))


@bp.route("/frontiers")
def frontiers():
    items = Frontier.query.order_by(Frontier.published_on.desc()).all()
    return render_template("admin/frontiers.html", frontiers=items)


@bp.route("/frontiers/new", methods=["GET", "POST"])
@bp.route("/frontiers/<int:frontier_id>/edit", methods=["GET", "POST"])
def frontier_form(frontier_id=None):
    frontier = Frontier.query.get_or_404(frontier_id) if frontier_id else None
    form = FrontierForm(obj=frontier)
    if form.validate_on_submit():
        target = frontier or Frontier()
        form.populate_obj(target)
        if not frontier:
            db.session.add(target)
        db.session.commit()
        flash("前沿资讯已保存。", "success")
        return redirect(url_for("admin.frontiers"))
    return render_template("admin/frontier_form.html", form=form, frontier=frontier)


@bp.route("/frontiers/<int:frontier_id>/delete", methods=["POST"])
def frontier_delete(frontier_id):
    frontier = Frontier.query.get_or_404(frontier_id)
    db.session.delete(frontier)
    db.session.commit()
    flash("前沿资讯已删除。", "info")
    return redirect(url_for("admin.frontiers"))


@bp.route("/videos")
def videos():
    videos = Video.query.order_by(Video.published_on.desc()).all()
    return render_template("admin/videos.html", videos=videos)


@bp.route("/videos/new", methods=["GET", "POST"])
@bp.route("/videos/<int:video_id>/edit", methods=["GET", "POST"])
def video_form(video_id=None):
    video = Video.query.get_or_404(video_id) if video_id else None
    form = VideoForm(obj=video)
    if form.validate_on_submit():
        target = video or Video()
        form.populate_obj(target)
        if not video:
            db.session.add(target)
        db.session.commit()
        flash("视频资源已保存。", "success")
        return redirect(url_for("admin.videos"))
    return render_template("admin/video_form.html", form=form, video=video)


@bp.route("/videos/<int:video_id>/delete", methods=["POST"])
def video_delete(video_id):
    video = Video.query.get_or_404(video_id)
    db.session.delete(video)
    db.session.commit()
    flash("视频已删除。", "info")
    return redirect(url_for("admin.videos"))


@bp.route("/ai-apps")
def ai_apps():
    apps = AIApplication.query.order_by(AIApplication.category, AIApplication.name).all()
    return render_template("admin/ai_apps.html", apps=apps)


@bp.route("/ai-apps/new", methods=["GET", "POST"])
@bp.route("/ai-apps/<int:app_id>/edit", methods=["GET", "POST"])
def ai_app_form(app_id=None):
    app_item = AIApplication.query.get_or_404(app_id) if app_id else None
    form = AIApplicationForm(obj=app_item)
    
    if request.method == "GET" and app_item:
        # 确保编辑时显示当前的logo值
        form.logo.data = app_item.logo or ""
    
    if form.validate_on_submit():
        target = app_item or AIApplication()
        form.populate_obj(target)

        target.logo = _normalize_media_path(form.logo.data)

        if not app_item:
            db.session.add(target)

        try:
            db.session.commit()
            flash("AI 应用信息已保存。", "success")
            return redirect(url_for("admin.ai_apps"))
        except Exception:
            db.session.rollback()
            flash("数据库保存失败，请重试。", "danger")
    elif request.method == "POST":
        flash("表单验证失败，请检查输入内容。", "danger")

    return render_template("admin/ai_app_form.html", form=form, app_item=app_item)


@bp.route("/ai-apps/<int:app_id>/delete", methods=["POST"])
def ai_app_delete(app_id):
    app_item = AIApplication.query.get_or_404(app_id)
    db.session.delete(app_item)
    db.session.commit()
    flash("AI 应用已删除。", "info")
    return redirect(url_for("admin.ai_apps"))


@bp.route("/stats")
def stats():
    app_stats = SiteStat.query.order_by(SiteStat.id).all()
    article_views = db.session.query(func.sum(Article.views)).scalar() or 0
    video_total = Video.query.count()
    app_total = AIApplication.query.count()
    return render_template(
        "admin/stats.html",
        stats=app_stats,
        article_views=article_views,
        video_total=video_total,
        app_total=app_total,
    )


@bp.route("/stats/new", methods=["GET", "POST"])
@bp.route("/stats/<int:stat_id>/edit", methods=["GET", "POST"])
def stat_form(stat_id=None):
    stat = SiteStat.query.get_or_404(stat_id) if stat_id else None
    form = SiteStatForm(obj=stat)
    if form.validate_on_submit():
        target = stat or SiteStat()
        form.populate_obj(target)
        if not stat:
            db.session.add(target)
        db.session.commit()
        flash("指标已保存。", "success")
        return redirect(url_for("admin.stats"))
    return render_template("admin/stat_form.html", form=form, stat=stat)


@bp.route("/stats/<int:stat_id>/delete", methods=["POST"])
def stat_delete(stat_id):
    stat = SiteStat.query.get_or_404(stat_id)
    db.session.delete(stat)
    db.session.commit()
    flash("指标已删除。", "info")
    return redirect(url_for("admin.stats"))


@bp.route("/settings", methods=["GET", "POST"])
def site_settings():
    toggle_form = SiteToggleForm()
    logo_form = LogoUploadForm()

    if request.method == "GET":
        toggle_form.show_practice.data = _get_setting_bool("show_practice", True)
        toggle_form.show_ai_apps.data = _get_setting_bool("show_ai_apps", True)
        toggle_form.show_videos.data = _get_setting_bool("show_videos", True)
        toggle_form.show_frontiers.data = _get_setting_bool("show_frontiers", True)
        toggle_form.show_community.data = _get_setting_bool("show_community", True)
        toggle_form.show_about.data = _get_setting_bool("show_about", True)
    elif request.form.get("form-name") == "toggle" and toggle_form.validate_on_submit():
        _set_setting("show_practice", "1" if toggle_form.show_practice.data else "0")
        _set_setting("show_ai_apps", "1" if toggle_form.show_ai_apps.data else "0")
        _set_setting("show_videos", "1" if toggle_form.show_videos.data else "0")
        _set_setting("show_frontiers", "1" if toggle_form.show_frontiers.data else "0")
        _set_setting("show_community", "1" if toggle_form.show_community.data else "0")
        _set_setting("show_about", "1" if toggle_form.show_about.data else "0")
        db.session.commit()
        flash("站点页面显示设置已更新。", "success")
        return redirect(url_for("admin.site_settings"))
    elif request.form.get("form-name") == "logo" and logo_form.validate_on_submit():
        file = logo_form.logo_file.data
        if file:
            filename = secure_filename(file.filename)
            ext = filename.rsplit(".", 1)[1].lower()
            unique_name = f"site-logo-{uuid.uuid4().hex}.{ext}"
            upload_folder = current_app.config.get('UPLOAD_FOLDER')
            if not upload_folder:
                flash("未配置上传目录。", "danger")
            else:
                file_path = os.path.join(upload_folder, unique_name)
                file.save(file_path)
                _set_setting("site_logo", f"uploads/{unique_name}")
                db.session.commit()
                flash("站点 Logo 已更新。", "success")
                return redirect(url_for("admin.site_settings"))

    current_logo = _get_setting("site_logo", "")
    return render_template(
        "admin/site_settings.html",
        toggle_form=toggle_form,
        logo_form=logo_form,
        current_logo=current_logo,
    )


@bp.route("/about/settings", methods=["GET", "POST"])
def about_settings():
    about = AboutContent.query.first()
    if not about:
        about = AboutContent()
        db.session.add(about)
        db.session.commit()
    form = AboutContentForm(obj=about)
    if form.validate_on_submit():
        form.populate_obj(about)
        db.session.commit()
        flash("关于中心内容已保存。", "success")
        return redirect(url_for("admin.about_settings"))
    return render_template("admin/about_settings.html", form=form)


@bp.route("/uploads", methods=["POST"])
@csrf.exempt
def upload_image():
    """处理图片上传，支持CKEditor 5和直接文件上传"""
    if not _is_authenticated():
        return jsonify({"error": "未授权"}), 401
    
    # CKEditor 5上传的文件参数名为 'upload'
    file = request.files.get('upload')
    
    if not file or file.filename == '':
        return jsonify({
            "error": {
                "message": "未选择文件"
            }
        }), 400
    
    if not _allowed_file(file.filename):
        return jsonify({
            "error": {
                "message": "文件类型不支持，请上传 JPG、PNG、GIF、WebP、SVG 或 BMP 格式的图片"
            }
        }), 400
    
    try:
        filename = secure_filename(file.filename)
        ext = filename.rsplit('.', 1)[1].lower()
        unique_name = f"{uuid.uuid4().hex}.{ext}"
        
        # 确保上传目录存在
        upload_folder = current_app.config.get('UPLOAD_FOLDER')
        if not upload_folder:
            return jsonify({
                "error": {
                    "message": "未配置上传目录"
                }
            }), 500
        
        # 创建上传目录（如果不存在）
        os.makedirs(upload_folder, exist_ok=True)
        
        file_path = os.path.join(upload_folder, unique_name)
        file.save(file_path)
        
        # 生成访问URL (不使用_external=True，使用相对路径)
        url = url_for('static', filename=f'uploads/{unique_name}')
        
        # 返回CKEditor 5需要的格式
        return jsonify({
            "uploaded": True,
            "url": url,
            "default": url
        })
        
    except Exception as e:
        return jsonify({
            "error": {
                "message": f"上传失败: {str(e)}"
            }
        }), 500


@bp.route("/comments")
def comments_redirect():
    return redirect(url_for("admin.community_admin"))


@bp.route("/community")
def community_admin():
    qas = CommunityQA.query.order_by(CommunityQA.id).all()
    comments = Comment.query.order_by(Comment.created_at.desc()).all()
    return render_template("admin/community.html", qas=qas, comments=comments)


@bp.route("/community/qa/new", methods=["GET", "POST"])
@bp.route("/community/qa/<int:qa_id>/edit", methods=["GET", "POST"])
def qa_form(qa_id=None):
    qa = CommunityQA.query.get_or_404(qa_id) if qa_id else None
    form = CommunityQAForm(obj=qa)
    if form.validate_on_submit():
        target = qa or CommunityQA()
        form.populate_obj(target)
        if not qa:
            db.session.add(target)
        db.session.commit()
        flash("问答已保存。", "success")
        return redirect(url_for("admin.community_admin"))
    return render_template("admin/qa_form.html", form=form, qa=qa)


@bp.route("/community/qa/<int:qa_id>/delete", methods=["POST"])
def qa_delete(qa_id):
    qa = CommunityQA.query.get_or_404(qa_id)
    db.session.delete(qa)
    db.session.commit()
    flash("问答已删除。", "info")
    return redirect(url_for("admin.community_admin"))


@bp.route("/comments/<int:comment_id>/delete", methods=["POST"])
def comment_delete(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    db.session.delete(comment)
    db.session.commit()
    flash("评论已删除。", "info")
    return redirect(url_for("admin.community_admin"))


@bp.route("/partners")
def partners():
    items = Partner.query.order_by(Partner.created_at.desc()).all()
    return render_template("admin/partners.html", partners=items)


@bp.route("/partners/new", methods=["GET", "POST"])
@bp.route("/partners/<int:partner_id>/edit", methods=["GET", "POST"])
def partner_form(partner_id=None):
    partner = Partner.query.get_or_404(partner_id) if partner_id else None
    form = PartnerForm(obj=partner)
    if form.validate_on_submit():
        target = partner or Partner()
        form.populate_obj(target)
        if not partner:
            db.session.add(target)
        db.session.commit()
        flash("合作伙伴信息已保存。", "success")
        return redirect(url_for("admin.partners"))
    return render_template("admin/partner_form.html", form=form, partner=partner)


@bp.route("/partners/<int:partner_id>/delete", methods=["POST"])
def partner_delete(partner_id):
    partner = Partner.query.get_or_404(partner_id)
    db.session.delete(partner)
    db.session.commit()
    flash("合作伙伴已删除。", "info")
    return redirect(url_for("admin.partners"))


@bp.route("/users")
def users():
    users = User.query.order_by(User.joined_at.desc()).all()
    return render_template("admin/users.html", users=users)


@bp.route("/change-password", methods=["GET", "POST"])
def change_password():
    form = AdminPasswordChangeForm()

    if form.validate_on_submit():
        admin = AdminUser.query.get(session.get("admin_user_id"))

        if not admin or not admin.check_password(form.current_password.data):
            form.current_password.errors.append("当前密码不正确。")
        else:
            admin.set_password(form.new_password.data)
            db.session.commit()
            flash("密码修改成功！", "success")
            return redirect(url_for("admin.dashboard"))
    elif request.method == "POST":
        flash("表单验证失败，请检查输入内容。", "danger")

    return render_template("admin/change_password.html", form=form)





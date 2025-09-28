from flask import abort, flash, redirect, render_template, request, session, url_for
from sqlalchemy import func

from ...extensions import db
from ...forms import PortalLoginForm, PortalRegisterForm
from ...models import (
    AIApplication,
    AboutContent,
    Article,
    Comment,
    Frontier,
    Partner,
    PortalUser,
    SiteSetting,
    SiteStat,
    Video,
)

from . import bp


def _get_categories():
    rows = db.session.query(Article.category).distinct().all()
    return [row[0] for row in rows]


def _get_hot_articles(limit=4):
    """获取热门推荐文章
    只显示标记为热门的文章 (is_hot=True)
    """
    # 只获取标记为热门的文章，按浏览量和发布时间排序
    hot_articles = (
        Article.query
        .filter(Article.is_hot == True)
        .order_by(Article.views.desc(), Article.published_on.desc())
        .limit(limit)
        .all()
    )
    
    return hot_articles


def _get_portal_user():
    user_id = session.get("portal_user_id")
    if not user_id:
        return None
    return PortalUser.query.get(user_id)


def _is_page_enabled(key: str, default: bool = True) -> bool:
    setting = SiteSetting.query.filter_by(key=key).first()
    if not setting:
        return default
    return setting.value == "1"


def _get_nav_toggles():
    """获取导航开关变量"""
    return {
        'show_practice': _is_page_enabled("show_practice", True),
        'show_ai_apps': _is_page_enabled("show_ai_apps", True),
        'show_videos': _is_page_enabled("show_videos", True),
        'show_frontiers': _is_page_enabled("show_frontiers", True),
        'show_about': _is_page_enabled("show_about", True),
    }


def _require_page(key: str, default: bool = True):
    if not _is_page_enabled(key, default):
        abort(404)


@bp.route("/")
def index():
    featured = (
        Article.query.filter_by(is_featured=True)
        .order_by(Article.published_on.desc())
        .limit(3)
        .all()
    )
    latest_articles = Article.query.order_by(Article.published_on.desc()).limit(3).all()
    hot_articles = _get_hot_articles(4)
    # 根据设置决定是否获取科技前沿和视频资源
    frontiers = []
    if _is_page_enabled("show_frontiers", True):
        frontiers = Frontier.query.order_by(Frontier.published_on.desc()).limit(4).all()
    
    videos = []
    if _is_page_enabled("show_videos", True):
        videos = Video.query.order_by(Video.published_on.desc()).limit(3).all()
    from sqlalchemy import func
    
    # Calculate total view counts
    total_views = db.session.query(func.sum(Article.views)).scalar() or 0
    stats = [
        {"metric": "知识文章", "value": Article.query.count()},
        {"metric": "前沿动态", "value": Frontier.query.count()},
        {"metric": "视频资源", "value": Video.query.count()},
        {"metric": "总浏览次数", "value": total_views},
    ]

    return render_template(
        "main/index.html",
        featured=featured,
        latest_articles=latest_articles,
        hot_articles=hot_articles,
        frontiers=frontiers,
        videos=videos,
        stats=stats,
        categories=_get_categories(),
        portal_user=_get_portal_user(),
        nav_toggles=_get_nav_toggles(),
    )


@bp.route("/knowledge")
def knowledge_list():
    page = request.args.get("page", default=1, type=int)
    category = request.args.get("cat")

    query = Article.query.order_by(Article.published_on.desc())
    if category:
        query = query.filter(Article.category == category)

    pagination = query.paginate(page=page, per_page=6, error_out=False)

    return render_template(
        "main/knowledge_list.html",
        pagination=pagination,
        category=category,
        categories=_get_categories(),
        nav_toggles=_get_nav_toggles(),
    )


@bp.route("/knowledge/<int:article_id>")
def knowledge_detail(article_id):
    article = Article.query.get_or_404(article_id)
    article.views = (article.views or 0) + 1
    db.session.commit()

    related = (
        Article.query.filter(Article.category == article.category, Article.id != article.id)
        .order_by(Article.published_on.desc())
        .limit(3)
        .all()
    )
    hot_articles = _get_hot_articles(5)

    return render_template(
        "main/knowledge_detail.html",
        article=article,
        related=related,
        hot_articles=hot_articles,
        nav_toggles=_get_nav_toggles(),
    )


@bp.route("/frontier")
def frontier_list():
    page = request.args.get("page", default=1, type=int)
    pagination = Frontier.query.order_by(Frontier.published_on.desc()).paginate(
        page=page, per_page=8, error_out=False
    )
    return render_template("main/frontier_list.html", pagination=pagination, nav_toggles=_get_nav_toggles())


@bp.route("/frontier/<int:frontier_id>")
def frontier_detail(frontier_id):
    frontier = Frontier.query.get_or_404(frontier_id)
    related = (
        Frontier.query.filter(Frontier.id != frontier.id)
        .order_by(Frontier.published_on.desc())
        .limit(5)
        .all()
    )
    return render_template("main/frontier_detail.html", frontier=frontier, related=related, nav_toggles=_get_nav_toggles())


@bp.route("/practice")
def practice():
    _require_page("show_practice")
    return render_template("main/practice.html", nav_toggles=_get_nav_toggles())


@bp.route("/ai-apps")
def ai_apps():
    _require_page("show_ai_apps")
    apps = AIApplication.query.order_by(AIApplication.category, AIApplication.name).all()
    return render_template("main/ai_apps.html", apps=apps, nav_toggles=_get_nav_toggles())


@bp.route("/videos")
def videos():
    _require_page("show_videos")
    video_list = Video.query.order_by(Video.published_on.desc()).all()
    return render_template("main/videos.html", videos=video_list, nav_toggles=_get_nav_toggles())


@bp.route("/community")
def community():
    abort(404)


@bp.route("/about")
def about():
    _require_page("show_about")
    about_content = AboutContent.query.first()
    partners = Partner.query.order_by(Partner.name).all()
    stats = SiteStat.query.order_by(SiteStat.id).all()
    return render_template("main/about.html", about=about_content, partners=partners, stats=stats, nav_toggles=_get_nav_toggles())


@bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("portal_user_id"):
        flash("您已登录，可直接访问平台内容。", "info")
        return redirect(url_for("main.index"))

    form = PortalLoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = PortalUser.query.filter(func.lower(PortalUser.email) == email).first()
        if user and user.check_password(form.password.data):
            session["portal_user_id"] = user.id
            session.permanent = bool(form.remember.data)
            flash("登录成功，欢迎回来。", "success")
            next_url = request.args.get("next")
            return redirect(next_url or url_for("main.index"))
        flash("邮箱或密码不正确。", "danger")
    return render_template("main/auth_login.html", form=form, nav_toggles=_get_nav_toggles())


@bp.route("/register", methods=["GET", "POST"])
def register():
    if session.get("portal_user_id"):
        flash("您已登录，无需重复注册。", "info")
        return redirect(url_for("main.index"))

    form = PortalRegisterForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        exists = PortalUser.query.filter(func.lower(PortalUser.email) == email).first()
        if exists:
            form.email.errors.append("该邮箱已注册，请直接登录。")
        else:
            user = PortalUser(
                name=form.name.data.strip(),
                organization=form.organization.data.strip() if form.organization.data else "",
                email=email,
            )
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            session["portal_user_id"] = user.id
            session.permanent = True
            flash("注册成功，已自动登录。", "success")
            return redirect(url_for("main.index"))
    return render_template("main/auth_register.html", form=form, nav_toggles=_get_nav_toggles())


@bp.route("/logout")
def logout():
    session.pop("portal_user_id", None)
    flash("已退出登录。", "info")
    return redirect(url_for("main.index"))



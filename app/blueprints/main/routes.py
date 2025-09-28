from flask import abort, flash, redirect, render_template, request, session, url_for
from sqlalchemy import func

from ...extensions import db
from ...forms import PortalLoginForm, PortalRegisterForm
from ...models import (
    AIApplication,
    AboutContent,
    Article,
    Comment,
    CommunityQA,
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
    优先级：
    1. 标记为热门的文章 (is_hot=True)
    2. 高浏览量的文章
    3. 最近发布的文章
    """
    from datetime import datetime, timedelta
    
    # 获取最近30天的文章
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_articles = Article.query.filter(Article.published_on >= thirty_days_ago)
    
    # 优先显示标记为热门的文章
    hot_flagged = recent_articles.filter(Article.is_hot == True).limit(limit // 2).all()
    
    # 如果热门文章不够，补充高浏览量的文章
    remaining = limit - len(hot_flagged)
    if remaining > 0:
        high_view_articles = (
            recent_articles
            .filter(Article.is_hot == False)
            .order_by(Article.views.desc(), Article.published_on.desc())
            .limit(remaining)
            .all()
        )
        hot_flagged.extend(high_view_articles)
    
    # 如果还是不够，获取更早的文章
    if len(hot_flagged) < limit:
        remaining = limit - len(hot_flagged)
        older_articles = (
            Article.query
            .filter(Article.published_on < thirty_days_ago)
            .order_by(Article.is_hot.desc(), Article.views.desc())
            .limit(remaining)
            .all()
        )
        hot_flagged.extend(older_articles)
    
    return hot_flagged[:limit]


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
    latest_articles = Article.query.order_by(Article.published_on.desc()).limit(6).all()
    hot_articles = _get_hot_articles(4)
    frontiers = Frontier.query.order_by(Frontier.published_on.desc()).limit(4).all()
    videos = Video.query.order_by(Video.published_on.desc()).limit(3).all()
    stats = SiteStat.query.order_by(SiteStat.id).all()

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
    comments = (
        Comment.query.filter_by(source_type="article", source_id=article.id)
        .order_by(Comment.created_at.desc())
        .all()
    )
    hot_articles = _get_hot_articles(5)

    return render_template(
        "main/knowledge_detail.html",
        article=article,
        related=related,
        comments=comments,
        hot_articles=hot_articles,
    )


@bp.route("/frontier")
def frontier_list():
    page = request.args.get("page", default=1, type=int)
    pagination = Frontier.query.order_by(Frontier.published_on.desc()).paginate(
        page=page, per_page=8, error_out=False
    )
    return render_template("main/frontier_list.html", pagination=pagination)


@bp.route("/frontier/<int:frontier_id>")
def frontier_detail(frontier_id):
    frontier = Frontier.query.get_or_404(frontier_id)
    related = (
        Frontier.query.filter(Frontier.id != frontier.id)
        .order_by(Frontier.published_on.desc())
        .limit(5)
        .all()
    )
    return render_template("main/frontier_detail.html", frontier=frontier, related=related)


@bp.route("/practice")
def practice():
    _require_page("show_practice")
    return render_template("main/practice.html")


@bp.route("/ai-apps")
def ai_apps():
    _require_page("show_ai_apps")
    apps = AIApplication.query.order_by(AIApplication.category, AIApplication.name).all()
    return render_template("main/ai_apps.html", apps=apps)


@bp.route("/videos")
def videos():
    _require_page("show_videos")
    video_list = Video.query.order_by(Video.published_on.desc()).all()
    return render_template("main/videos.html", videos=video_list)


@bp.route("/community")
def community():
    _require_page("show_community")
    comments = (
        Comment.query.order_by(Comment.created_at.desc())
        .limit(24)
        .all()
    )
    qas = CommunityQA.query.order_by(CommunityQA.category).all()
    return render_template("main/community.html", comments=comments, qas=qas)


@bp.route("/about")
def about():
    _require_page("show_about")
    about_content = AboutContent.query.first()
    partners = Partner.query.order_by(Partner.name).all()
    stats = SiteStat.query.order_by(SiteStat.id).all()
    return render_template("main/about.html", about=about_content, partners=partners, stats=stats)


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
    return render_template("main/auth_login.html", form=form)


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
    return render_template("main/auth_register.html", form=form)


@bp.route("/logout")
def logout():
    session.pop("portal_user_id", None)
    flash("已退出登录。", "info")
    return redirect(url_for("main.index"))

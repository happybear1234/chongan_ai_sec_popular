import os
from datetime import datetime

from flask import Flask, current_app, render_template, request, session, url_for
from flask_wtf.csrf import generate_csrf

from .config import DevConfig, ProdConfig
from .extensions import csrf, db, migrate


def create_app(config_class=None):
    app = Flask(__name__, instance_relative_config=True)

    if config_class is None:
        env = os.getenv("FLASK_ENV", "development")
        config_class = DevConfig if env == "development" else ProdConfig

    app.config.from_object(config_class)
    max_size = os.getenv("MAX_CONTENT_LENGTH")
    if max_size is not None:
        try:
            app.config["MAX_CONTENT_LENGTH"] = int(max_size)
        except ValueError:
            app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024

    if app.config.get("MAX_CONTENT_LENGTH") is None:
        app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024

    app.logger.info("MAX_CONTENT_LENGTH set to %s bytes", app.config.get("MAX_CONTENT_LENGTH"))

    _ensure_instance_folder(app)
    _ensure_upload_folder(app)
    _register_extensions(app)
    _register_blueprints(app)
    _register_error_handlers(app)
    _register_context_processors(app)
    _register_cli(app)

    @app.before_request
    def log_payload_size():
        length = request.content_length or 0
        current_app.logger.info("Incoming request size: %s bytes", length)

    return app


def _ensure_instance_folder(app: Flask) -> None:
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass


def _ensure_upload_folder(app: Flask) -> None:
    upload_path = app.config.get("UPLOAD_FOLDER")
    if upload_path:
        try:
            os.makedirs(upload_path, exist_ok=True)
        except OSError:
            pass


def _register_extensions(app: Flask) -> None:
    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)


def _register_blueprints(app: Flask) -> None:
    from .blueprints.main import bp as main_bp
    from .blueprints.admin import bp as admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(404)
    def not_found(error):  # noqa: D401
        return render_template("main/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("main/500.html"), 500


def _register_context_processors(app: Flask) -> None:
    @app.context_processor
    def inject_global_values():
        from .models import PortalUser, SiteSetting

        portal_user = None
        user_id = session.get("portal_user_id")
        if user_id:
            portal_user = PortalUser.query.get(user_id)

        def get_setting(key: str, default: str = "") -> str:
            setting = SiteSetting.query.filter_by(key=key).first()
            return setting.value if setting else default

        nav_toggles = {
            "show_practice": get_setting("show_practice", "1") == "1",
            "show_ai_apps": get_setting("show_ai_apps", "1") == "1",
            "show_videos": get_setting("show_videos", "1") == "1",
            "show_frontiers": get_setting("show_frontiers", "1") == "1",
            "show_community": False,
            "show_about": get_setting("show_about", "1") == "1",
        }

        logo_path = get_setting("site_logo", "")
        logo_url = url_for("static", filename=logo_path) if logo_path else None

        def csrf_token() -> str:
            return generate_csrf()

        return {
            "current_year": datetime.utcnow().year,
            "is_admin_authenticated": bool(session.get("admin_user_id")),
            "portal_user": portal_user,
            "nav_toggles": nav_toggles,
            "site_logo_url": logo_url,
            "csrf_token": csrf_token,
        }


def _register_cli(app: Flask) -> None:
    @app.cli.command("seed-data")
    def seed_data():
        """Populate the database with demo data."""
        from .seed import run_seed

        run_seed()
        print("Mock data inserted.")

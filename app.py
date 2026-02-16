from flask import Flask, render_template
from config import DevelopmentConfig
from utils.database import init_db


def create_app(config_class=DevelopmentConfig):
    app = Flask(__name__)
    app.config.from_object(config_class)

    init_db()

    from blueprints.main import main_bp
    from blueprints.articles import articles_bp
    from blueprints.dashboard import dashboard_bp
    from blueprints.explorer import explorer_bp
    from blueprints.blog import blog_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(articles_bp, url_prefix="/articles")
    app.register_blueprint(dashboard_bp, url_prefix="/dashboard")
    app.register_blueprint(explorer_bp, url_prefix="/explorer")
    app.register_blueprint(blog_bp, url_prefix="/blog")

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    @app.context_processor
    def inject_site_meta():
        return {
            "site_name": app.config["SITE_NAME"],
            "site_url": app.config["SITE_URL"],
            "site_description": app.config["SITE_DESCRIPTION"],
        }

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=8080)

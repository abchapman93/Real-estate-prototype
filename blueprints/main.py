from flask import Blueprint, render_template, make_response
from articles.content import ARTICLES
from utils.database import get_recent_posts

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    hero = ARTICLES[0]
    tiles = ARTICLES[1:]
    posts = get_recent_posts(limit=5)
    return render_template("index.html", hero=hero, tiles=tiles, posts=posts)


@main_bp.route("/sitemap.xml")
def sitemap():
    from flask import current_app
    articles = ARTICLES
    posts = get_recent_posts(limit=100)
    resp = make_response(render_template(
        "sitemap.xml",
        articles=articles,
        posts=posts,
        site_url=current_app.config["SITE_URL"],
    ))
    resp.headers["Content-Type"] = "application/xml"
    return resp


@main_bp.route("/robots.txt")
def robots():
    from flask import current_app
    site_url = current_app.config["SITE_URL"]
    content = f"User-agent: *\nAllow: /\nDisallow: /blog/create\nSitemap: {site_url}/sitemap.xml\n"
    resp = make_response(content)
    resp.headers["Content-Type"] = "text/plain"
    return resp

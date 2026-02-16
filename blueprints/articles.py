from flask import Blueprint, render_template, abort
from articles.content import get_article_by_slug

articles_bp = Blueprint("articles", __name__)


@articles_bp.route("/<slug>")
def article_detail(slug):
    article = get_article_by_slug(slug)
    if article is None:
        abort(404)
    return render_template("article.html", article=article)

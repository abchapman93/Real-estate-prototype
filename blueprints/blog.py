from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from utils.database import save_post, get_all_posts, get_post_by_id

blog_bp = Blueprint("blog", __name__)


@blog_bp.route("/")
def feed():
    posts = get_all_posts()
    return render_template("blog/feed.html", posts=posts)


@blog_bp.route("/create", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "").strip()
        if not title or not body:
            flash("Both title and body are required.", "error")
        else:
            save_post(title, body)
            flash("Post published!", "success")
            return redirect(url_for("blog.feed"))
    return render_template("blog/create.html")


@blog_bp.route("/<int:post_id>")
def post_detail(post_id):
    post = get_post_by_id(post_id)
    if post is None:
        abort(404)
    return render_template("blog/post.html", post=post)

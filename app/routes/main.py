from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask import current_app
from app.models import Post, Category, Tag
from app import db

main = Blueprint('main', __name__)

@main.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config['PER_PAGE']
    pagination = Post.query.order_by(Post.create_time.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    posts = pagination.items
    categories = Category.query.all()
    return render_template('main/index.html', posts=posts, pagination=pagination, 
                          categories=categories, current_category=None)

@main.route('/post/<int:post_id>')
def post(post_id):
    post = Post.query.get_or_404(post_id)
    post.views += 1
    db.session.commit()
    categories = Category.query.all()
    return render_template('main/post.html', post=post, categories=categories)

@main.route('/category/<int:category_id>')
def category(category_id):
    category = Category.query.get_or_404(category_id)
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config['PER_PAGE']
    pagination = category.posts.order_by(Post.create_time.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    posts = pagination.items
    categories = Category.query.all()
    return render_template('main/index.html', posts=posts, pagination=pagination,
                          categories=categories, current_category=category)

@main.route('/about')
def about():
    categories = Category.query.all()
    return render_template('main/about.html', categories=categories)

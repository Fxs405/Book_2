from flask import Blueprint, render_template, request, redirect, url_for, flash, session, make_response
from flask import current_app
from app.models import Post, Category, Tag, Comment
from app import db
import random
from datetime import datetime, timedelta

main = Blueprint('main', __name__)

def generate_captcha():
    num1 = random.randint(1, 10)
    num2 = random.randint(1, 10)
    op = random.choice(['+', '-', '×'])
    if op == '+':
        answer = num1 + num2
    elif op == '-':
        num1, num2 = max(num1, num2), min(num1, num2)
        answer = num1 - num2
    else:
        answer = num1 * num2
    session['captcha_answer'] = answer
    return f'{num1} {op} {num2} = ?'

def check_view_cookie(post_id):
    cookie_key = f'viewed_post_{post_id}'
    last_viewed = request.cookies.get(cookie_key)
    if last_viewed:
        last_time = datetime.strptime(last_viewed, '%Y-%m-%d %H:%M:%S')
        if datetime.now() - last_time < timedelta(hours=1):
            return False
    return True

def set_view_cookie(response, post_id):
    cookie_key = f'viewed_post_{post_id}'
    expire_time = datetime.now() + timedelta(days=1)
    response.set_cookie(cookie_key, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 
                        expires=expire_time)
    return response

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

@main.route('/search')
def search():
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config['PER_PAGE']
    posts = []
    pagination = None
    
    if query:
        pagination = Post.query.filter(
            Post.title.contains(query) | Post.content.contains(query)
        ).order_by(Post.create_time.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        posts = pagination.items
    
    categories = Category.query.all()
    return render_template('main/search.html', posts=posts, pagination=pagination, 
                          categories=categories, query=query)

@main.route('/post/<int:post_id>', methods=['GET', 'POST'])
def post(post_id):
    post = Post.query.get_or_404(post_id)
    categories = Category.query.all()
    
    if request.method == 'GET':
        if check_view_cookie(post_id):
            post.views += 1
            db.session.commit()
        captcha = generate_captcha()
        response = make_response(render_template('main/post.html', post=post, categories=categories, captcha=captcha))
        response = set_view_cookie(response, post_id)
        return response
    
    if request.method == 'POST':
        author = request.form.get('author', '').strip()
        content = request.form.get('content', '').strip()
        captcha_input = request.form.get('captcha', '')
        
        if not author or not content:
            flash('昵称和评论内容不能为空', 'error')
            captcha = generate_captcha()
            return render_template('main/post.html', post=post, categories=categories, captcha=captcha)
        
        correct_answer = session.get('captcha_answer')
        try:
            if int(captcha_input) != correct_answer:
                flash('验证码错误，请重新输入', 'error')
                captcha = generate_captcha()
                return render_template('main/post.html', post=post, categories=categories, captcha=captcha)
        except (ValueError, TypeError):
            flash('验证码错误，请重新输入', 'error')
            captcha = generate_captcha()
            return render_template('main/post.html', post=post, categories=categories, captcha=captcha)
        
        comment = Comment(author=author, content=content, post_id=post_id)
        db.session.add(comment)
        db.session.commit()
        
        flash('评论发表成功！', 'success')
        session.pop('captcha_answer', None)
        return redirect(url_for('main.post', post_id=post_id))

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

from flask import Blueprint, render_template, request, redirect, url_for, flash, make_response, session
from flask import current_app
from datetime import datetime, timedelta
import random
import hashlib
from app.models import Post, Category, Tag, Comment
from app import db

main = Blueprint('main', __name__)

VIEWS_COOKIE_PREFIX = 'post_view_'
VIEWS_COOKIE_EXPIRE_HOURS = 24

def generate_captcha():
    num1 = random.randint(1, 20)
    num2 = random.randint(1, 20)
    operation = random.choice(['+', '-'])
    
    if operation == '+':
        answer = num1 + num2
        question = f"{num1} + {num2} = ?"
    else:
        if num1 < num2:
            num1, num2 = num2, num1
        answer = num1 - num2
        question = f"{num1} - {num2} = ?"
    
    answer_hash = hashlib.sha256(str(answer).encode()).hexdigest()
    session['captcha_hash'] = answer_hash
    session['captcha_time'] = datetime.now().isoformat()
    
    return question

def verify_captcha(user_answer):
    if 'captcha_hash' not in session or 'captcha_time' not in session:
        return False
    
    try:
        captcha_time = datetime.fromisoformat(session['captcha_time'])
        if datetime.now() - captcha_time > timedelta(minutes=10):
            session.pop('captcha_hash', None)
            session.pop('captcha_time', None)
            return False
    except:
        return False
    
    user_answer_hash = hashlib.sha256(str(user_answer).strip().encode()).hexdigest()
    
    if user_answer_hash == session.get('captcha_hash'):
        session.pop('captcha_hash', None)
        session.pop('captcha_time', None)
        return True
    return False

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

@main.route('/post/<int:post_id>', methods=['GET', 'POST'])
def post(post_id):
    post = Post.query.get_or_404(post_id)
    categories = Category.query.all()
    
    views_cookie_name = f"{VIEWS_COOKIE_PREFIX}{post_id}"
    if views_cookie_name not in request.cookies:
        post.views += 1
        db.session.commit()
    
    if request.method == 'POST':
        nickname = request.form.get('nickname', '').strip()
        email = request.form.get('email', '').strip()
        content = request.form.get('content', '').strip()
        captcha_answer = request.form.get('captcha', '').strip()
        
        if not nickname or not content:
            flash('昵称和评论内容不能为空', 'error')
        elif not verify_captcha(captcha_answer):
            flash('验证码错误或已过期，请重试', 'error')
        else:
            comment = Comment(
                nickname=nickname,
                email=email if email else None,
                content=content,
                post_id=post_id
            )
            db.session.add(comment)
            db.session.commit()
            flash('评论发表成功！', 'success')
            return redirect(url_for('main.post', post_id=post_id))
    
    captcha_question = generate_captcha()
    comments = post.comments.filter_by(is_visible=True).order_by(Comment.create_time.desc()).all()
    
    response = make_response(render_template(
        'main/post.html', 
        post=post, 
        categories=categories, 
        comments=comments,
        captcha_question=captcha_question
    ))
    
    if views_cookie_name not in request.cookies:
        expire_time = datetime.now() + timedelta(hours=VIEWS_COOKIE_EXPIRE_HOURS)
        response.set_cookie(
            views_cookie_name,
            '1',
            expires=expire_time,
            httponly=True
        )
    
    return response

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

@main.route('/search')
def search():
    query = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config['PER_PAGE']
    categories = Category.query.all()
    
    if not query:
        return render_template('main/search.html', 
                             posts=[], 
                             pagination=None, 
                             query='',
                             categories=categories)
    
    pagination = Post.query.filter(
        db.or_(
            Post.title.contains(query),
            Post.content.contains(query)
        )
    ).order_by(Post.create_time.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    posts = pagination.items
    
    return render_template('main/search.html', 
                         posts=posts, 
                         pagination=pagination, 
                         query=query,
                         categories=categories)

@main.route('/about')
def about():
    categories = Category.query.all()
    return render_template('main/about.html', categories=categories)

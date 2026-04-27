from flask import Blueprint, render_template, request, redirect, url_for, flash, session, make_response
from flask import current_app
from datetime import datetime, timedelta
from xml.etree.ElementTree import Element, SubElement, tostring
import random
import json
from app.models import Post, Category, Tag, Comment
from app import db

main = Blueprint('main', __name__)

VIEW_COOLDOWN_SECONDS = 30

def generate_captcha():
    a = random.randint(1, 10)
    b = random.randint(1, 10)
    op = random.choice(['+', '-', '×'])
    if op == '+':
        answer = a + b
    elif op == '-':
        a, b = max(a, b), min(a, b)
        answer = a - b
    else:
        answer = a * b
    question = f'{a} {op} {b} = ?'
    session['captcha_answer'] = answer
    return question

def get_view_history():
    cookie = request.cookies.get('view_history')
    if cookie:
        try:
            return json.loads(cookie)
        except (json.JSONDecodeError, ValueError):
            return {}
    return {}

def should_count_view(post_id):
    history = get_view_history()
    post_id_str = str(post_id)
    if post_id_str not in history:
        return True
    last_view_time = datetime.fromtimestamp(history[post_id_str])
    if datetime.now() - last_view_time > timedelta(seconds=VIEW_COOLDOWN_SECONDS):
        return True
    return False

def update_view_history(post_id):
    history = get_view_history()
    history[str(post_id)] = datetime.now().timestamp()
    return json.dumps(history)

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
    
    if request.method == 'POST':
        content = request.form.get('content', '').strip()
        author = request.form.get('author', '').strip() or '匿名访客'
        captcha_input = request.form.get('captcha', '')
        
        if not content:
            flash('评论内容不能为空', 'error')
            return redirect(url_for('main.post', post_id=post_id))
        
        try:
            captcha_answer = session.get('captcha_answer')
            if captcha_answer is None or int(captcha_input) != captcha_answer:
                flash('验证码错误，请重新计算', 'error')
                return redirect(url_for('main.post', post_id=post_id))
        except (ValueError, TypeError):
            flash('验证码格式错误', 'error')
            return redirect(url_for('main.post', post_id=post_id))
        
        comment = Comment(content=content, author=author, post_id=post_id)
        db.session.add(comment)
        db.session.commit()
        
        session.pop('captcha_answer', None)
        flash('评论发表成功！', 'success')
        return redirect(url_for('main.post', post_id=post_id))
    
    if request.method == 'GET':
        if should_count_view(post_id):
            post.views += 1
            db.session.commit()
    
    captcha_question = generate_captcha()
    comments = post.comments.all()
    
    resp = make_response(render_template('main/post.html', post=post, categories=categories,
                                         captcha_question=captcha_question, comments=comments))
    
    if should_count_view(post_id):
        view_history = update_view_history(post_id)
        expires = datetime.now() + timedelta(days=30)
        resp.set_cookie('view_history', view_history, expires=expires)
    
    return resp

@main.route('/search')
def search():
    keyword = request.args.get('keyword', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config['PER_PAGE']
    categories = Category.query.all()
    
    if keyword:
        pagination = Post.query.filter(
            (Post.title.like(f'%{keyword}%')) | 
            (Post.content.like(f'%{keyword}%'))
        ).order_by(Post.create_time.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        posts = pagination.items
    else:
        pagination = None
        posts = []
    
    return render_template('main/search.html', posts=posts, pagination=pagination,
                          categories=categories, keyword=keyword)

@main.route('/rss')
def rss():
    from xml.etree.ElementTree import Element, SubElement, tostring
    from flask import Response
    
    rss = Element('rss')
    rss.set('version', '2.0')
    rss.set('xmlns:atom', 'http://www.w3.org/2005/Atom')
    
    channel = SubElement(rss, 'channel')
    
    atom_link = SubElement(channel, 'atom:link')
    atom_link.set('href', url_for('main.rss', _external=True))
    atom_link.set('rel', 'self')
    atom_link.set('type', 'application/rss+xml')
    
    SubElement(channel, 'title').text = '我的博客'
    SubElement(channel, 'link').text = url_for('main.index', _external=True)
    SubElement(channel, 'description').text = '一个简单的个人博客系统'
    SubElement(channel, 'language').text = 'zh-cn'
    
    latest_posts = Post.query.order_by(Post.create_time.desc()).limit(10).all()
    
    for post in latest_posts:
        item = SubElement(channel, 'item')
        SubElement(item, 'title').text = post.title
        SubElement(item, 'link').text = url_for('main.post', post_id=post.id, _external=True)
        SubElement(item, 'guid').text = url_for('main.post', post_id=post.id, _external=True)
        SubElement(item, 'description').text = post.content[:200] + '...' if len(post.content) > 200 else post.content
        if post.create_time:
            SubElement(item, 'pubDate').text = post.create_time.strftime('%a, %d %b %Y %H:%M:%S GMT')
        if post.category:
            SubElement(item, 'category').text = post.category.name
    
    xml_str = tostring(rss, encoding='unicode')
    xml_declaration = '<?xml version="1.0" encoding="UTF-8"?>\n'
    
    return Response(xml_declaration + xml_str, mimetype='application/rss+xml')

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

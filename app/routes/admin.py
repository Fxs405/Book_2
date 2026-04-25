from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
import markdown
import bleach
from app.models import User, Post, Category, Tag
from app import db

admin = Blueprint('admin', __name__)

ALLOWED_TAGS = [
    'a', 'abbr', 'acronym', 'b', 'blockquote', 'code',
    'dd', 'del', 'dl', 'dt', 'em', 'h1', 'h2', 'h3',
    'h4', 'h5', 'h6', 'hr', 'i', 'img', 'li', 'ol',
    'p', 'pre', 'q', 's', 'small', 'strike', 'strong',
    'sub', 'sup', 'table', 'tbody', 'td', 'tfoot', 'th',
    'thead', 'tr', 'ul', 'br', 'span'
]

ALLOWED_ATTRIBUTES = {
    'a': ['href', 'title'],
    'abbr': ['title'],
    'acronym': ['title'],
    'img': ['src', 'alt', 'title', 'width', 'height'],
}

def md_to_html(md_content):
    html_content = markdown.markdown(
        md_content,
        extensions=['extra', 'codehilite', 'toc', 'tables', 'fenced_code'],
        output_format='html'
    )
    clean_html = bleach.clean(
        html_content,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        styles=[],
        strip=True
    )
    return clean_html

@admin.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin.index'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('admin.index'))
        flash('用户名或密码错误', 'error')
    return render_template('admin/login.html')

@admin.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))

@admin.route('/')
@login_required
def index():
    return redirect(url_for('admin.posts'))

@admin.route('/posts')
@login_required
def posts():
    posts = Post.query.order_by(Post.create_time.desc()).all()
    return render_template('admin/posts.html', posts=posts)

@admin.route('/post/new', methods=['GET', 'POST'])
@login_required
def new_post():
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        category_id = request.form.get('category_id')
        tag_ids = request.form.getlist('tags')
        
        if not title or not content:
            flash('标题和内容不能为空', 'error')
            return redirect(url_for('admin.new_post'))
        
        html_content = md_to_html(content)
        post = Post(title=title, content=content, html_content=html_content, category_id=category_id)
        
        for tag_id in tag_ids:
            tag = Tag.query.get(tag_id)
            if tag:
                post.tags.append(tag)
        
        db.session.add(post)
        db.session.commit()
        flash('文章发布成功', 'success')
        return redirect(url_for('admin.posts'))
    
    categories = Category.query.all()
    tags = Tag.query.all()
    return render_template('admin/post_form.html', post=None, categories=categories, tags=tags)

@admin.route('/post/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        category_id = request.form.get('category_id')
        tag_ids = request.form.getlist('tags')
        
        if not title or not content:
            flash('标题和内容不能为空', 'error')
            return redirect(url_for('admin.edit_post', post_id=post_id))
        
        post.title = title
        post.content = content
        post.html_content = md_to_html(content)
        post.category_id = category_id
        
        post.tags = []
        for tag_id in tag_ids:
            tag = Tag.query.get(tag_id)
            if tag:
                post.tags.append(tag)
        
        db.session.commit()
        flash('文章更新成功', 'success')
        return redirect(url_for('admin.posts'))
    
    categories = Category.query.all()
    tags = Tag.query.all()
    return render_template('admin/post_form.html', post=post, categories=categories, tags=tags)

@admin.route('/post/<int:post_id>/delete', methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash('文章删除成功', 'success')
    return redirect(url_for('admin.posts'))

@admin.route('/categories')
@login_required
def categories():
    categories = Category.query.all()
    return render_template('admin/categories.html', categories=categories)

@admin.route('/category/new', methods=['POST'])
@login_required
def new_category():
    name = request.form.get('name')
    if not name:
        flash('分类名称不能为空', 'error')
        return redirect(url_for('admin.categories'))
    
    if Category.query.filter_by(name=name).first():
        flash('该分类已存在', 'error')
        return redirect(url_for('admin.categories'))
    
    category = Category(name=name)
    db.session.add(category)
    db.session.commit()
    flash('分类添加成功', 'success')
    return redirect(url_for('admin.categories'))

@admin.route('/category/<int:category_id>/edit', methods=['POST'])
@login_required
def edit_category(category_id):
    category = Category.query.get_or_404(category_id)
    name = request.form.get('name')
    
    if not name:
        flash('分类名称不能为空', 'error')
        return redirect(url_for('admin.categories'))
    
    existing = Category.query.filter_by(name=name).first()
    if existing and existing.id != category_id:
        flash('该分类已存在', 'error')
        return redirect(url_for('admin.categories'))
    
    category.name = name
    db.session.commit()
    flash('分类更新成功', 'success')
    return redirect(url_for('admin.categories'))

@admin.route('/category/<int:category_id>/delete', methods=['POST'])
@login_required
def delete_category(category_id):
    category = Category.query.get_or_404(category_id)
    if category.posts.count() > 0:
        flash('该分类下还有文章，无法删除', 'error')
        return redirect(url_for('admin.categories'))
    
    db.session.delete(category)
    db.session.commit()
    flash('分类删除成功', 'success')
    return redirect(url_for('admin.categories'))

@admin.route('/tags')
@login_required
def tags():
    tags = Tag.query.all()
    return render_template('admin/tags.html', tags=tags)

@admin.route('/tag/new', methods=['POST'])
@login_required
def new_tag():
    name = request.form.get('name')
    if not name:
        flash('标签名称不能为空', 'error')
        return redirect(url_for('admin.tags'))
    
    if Tag.query.filter_by(name=name).first():
        flash('该标签已存在', 'error')
        return redirect(url_for('admin.tags'))
    
    tag = Tag(name=name)
    db.session.add(tag)
    db.session.commit()
    flash('标签添加成功', 'success')
    return redirect(url_for('admin.tags'))

@admin.route('/tag/<int:tag_id>/delete', methods=['POST'])
@login_required
def delete_tag(tag_id):
    tag = Tag.query.get_or_404(tag_id)
    if tag.posts.count() > 0:
        flash('该标签下还有文章，无法删除', 'error')
        return redirect(url_for('admin.tags'))
    
    db.session.delete(tag)
    db.session.commit()
    flash('标签删除成功', 'success')
    return redirect(url_for('admin.tags'))

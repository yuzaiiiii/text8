"""
豆瓣电影评论爬虫Web应用
整合所有核心模块，提供Web界面
"""
import os
import re
import time
import threading
import functools
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

from core.config import Config
from core.logger import logger, logger_manager
from core.database import app_db_manager
from core.crawler import movie_crawler
from core.visualizer import visualizer


# 初始化Flask应用
app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

# 全局变量存储电影名称（使用线程锁保护）
_current_movie_name = ""
_movie_lock = threading.Lock()


def set_movie_name(name):
    """设置电影名称（线程安全）"""
    global _current_movie_name
    with _movie_lock:
        _current_movie_name = name


def get_movie_name():
    """获取电影名称（线程安全）"""
    with _movie_lock:
        return _current_movie_name


def init_database():
    """初始化数据库表"""
    try:
        conn = app_db_manager.get_connection()
        if not conn:
            return

        cursor = conn.cursor()

        # 创建用户表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) NOT NULL UNIQUE,
            email VARCHAR(100) NOT NULL UNIQUE,
            password_hash VARCHAR(128) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP NULL
        )
        """)

        # 创建爬取历史表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS crawl_history (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            movie_url VARCHAR(255) NOT NULL,
            movie_name VARCHAR(255),
            num_pages INT NOT NULL,
            crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
        """)

        conn.commit()
        logger.info("数据库表初始化成功")
    except Exception as e:
        logger.error(f"数据库初始化错误: {e}")
    finally:
        app_db_manager.close_connection()


def login_required(f):
    """登录验证装饰器"""
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/register', methods=['GET', 'POST'])
def register():
    """用户注册"""
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        # 验证输入
        if not username or not email or not password:
            flash('所有字段都必须填写', 'danger')
            return render_template('register.html')

        if password != confirm_password:
            flash('两次输入的密码不一致', 'danger')
            return render_template('register.html')

        if len(password) < 8:
            flash('密码长度至少需要8个字符', 'danger')
            return render_template('register.html')

        if not re.match(r'^[\w]{3,20}$', username):
            flash('用户名只能包含字母、数字和下划线，长度3-20个字符', 'danger')
            return render_template('register.html')

        # 检查用户名是否已存在
        existing_user = app_db_manager.fetch_one(
            "SELECT * FROM users WHERE username = %s", (username,)
        )

        if existing_user:
            flash('用户名已存在，请选择其他用户名', 'danger')
            return render_template('register.html')

        # 检查邮箱是否已存在
        existing_email = app_db_manager.fetch_one(
            "SELECT * FROM users WHERE email = %s", (email,)
        )

        if existing_email:
            flash('邮箱已被注册，请使用其他邮箱', 'danger')
            return render_template('register.html')

        # 创建新用户
        password_hash = generate_password_hash(password)
        app_db_manager.execute_query(
            "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)",
            (username, email, password_hash)
        )

        flash('注册成功！请登录', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """用户登录"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = app_db_manager.fetch_one(
            "SELECT * FROM users WHERE username = %s", (username,)
        )

        if user and check_password_hash(user[3], password):
            # 登录成功
            session['user_id'] = user[0]
            session['username'] = user[1]

            # 更新最后登录时间
            app_db_manager.execute_query(
                "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = %s", (user[0],)
            )

            flash('登录成功！', 'success')
            return redirect(url_for('index'))
        else:
            flash('用户名或密码错误', 'danger')

    return render_template('login.html')


@app.route('/logout')
def logout():
    """用户注销"""
    session.pop('user_id', None)
    session.pop('username', None)
    flash('您已成功注销', 'success')
    return redirect(url_for('login'))


@app.route('/', methods=['GET', 'POST'])
@login_required
def index():
    """主页"""
    if request.method == 'POST':
        movie_url = request.form.get('movie_url')
        num_pages_str = request.form.get('num_pages')

        if not movie_url:
            return render_template('index.html', error="请输入电影网址")

        try:
            num_pages = int(num_pages_str)
            if num_pages <= 0:
                raise ValueError("页数必须是正整数")
            if num_pages > Config.MAX_PAGES:
                num_pages = Config.MAX_PAGES
        except ValueError:
            return render_template('index.html', error="请输入有效的页数")

        # 保存爬取历史
        try:
            app_db_manager.execute_query(
                "INSERT INTO crawl_history (user_id, movie_url, movie_name, num_pages) VALUES (%s, %s, %s, %s)",
                (session['user_id'], movie_url, "爬取中...", num_pages)
            )
        except Exception as e:
            logger.error(f"保存爬取历史错误: {e}")

        # 重置电影名称
        set_movie_name("")

        # 启动爬虫线程
        thread = threading.Thread(target=run_crawler_thread, args=(movie_url, num_pages))
        thread.start()

        return redirect(url_for('results'))

    return render_template('index.html', username=session.get('username', ''))


@app.route('/results')
@login_required
def results():
    """结果页面"""
    timestamp = int(time.time())
    return render_template('results.html', timestamp=timestamp, movie_name=get_movie_name())


def run_crawler_thread(movie_url, num_pages):
    """爬虫线程函数"""
    try:
        logger.info(f"开始爬取: {movie_url} (页数: {num_pages})")

        # 爬取评论
        comments_list, all_comments = movie_crawler.crawl(movie_url, num_pages)

        # 更新电影名称
        set_movie_name(movie_crawler.get_current_movie_name())

        # 处理结果
        if comments_list:
            df = pd.DataFrame(comments_list)
            csv_path = Config.get_output_csv_path()
            df.to_csv(csv_path, index=False, encoding='utf-8-sig')
            logger.info(f'数据保存成功: {csv_path}')

            # 保存到数据库
            movie_crawler.save_to_database(comments_list, get_movie_name())

            # 生成可视化
            visualizer.generate_all_visualizations(df, all_comments)
        else:
            logger.warning("未抓取到任何评论数据")

        logger.info("爬取完成")
    except Exception as e:
        logger.error(f"爬虫线程错误: {e}")


@app.route('/static/<path:filename>')
def static_files(filename):
    """静态文件路由"""
    return send_from_directory('static', filename)


if __name__ == '__main__':
    # 初始化数据库
    init_database()

    # 启动应用
    app.run(debug=True, port=5000, threaded=True)

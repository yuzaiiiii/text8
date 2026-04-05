"""
配置管理模块
负责管理项目的所有配置参数，避免使用全局变量
"""
import os


class Config:
    """
    配置管理类
    使用类属性存储所有配置，避免全局变量
    """
    
    # 数据库配置
    DB_CONFIG = {
        'host': 'localhost',
        'user': 'root',
        'password': '123456',
        'database': 'movie_crawler_db'
    }
    
    # 爬虫数据库配置
    CRAWLER_DB_CONFIG = {
        'host': 'localhost',
        'user': 'root',
        'password': '123456',
        'database': 'douban_reviews'
    }
    
    # 应用配置
    SECRET_KEY = 'your_secret_key_here'
    
    # 路径配置
    @staticmethod
    def get_current_dir():
        """获取当前工作目录"""
        return os.getcwd()
    
    @staticmethod
    def get_font_path():
        """获取字体文件路径"""
        return os.path.join(Config.get_current_dir(), 'static', 'simhei.ttf')
    
    @staticmethod
    def get_stop_words_path():
        """获取停用词文件路径"""
        return os.path.join(Config.get_current_dir(), 'STOP_WORDS.txt')
    
    @staticmethod
    def get_output_csv_path():
        """获取输出CSV文件路径"""
        return os.path.join(Config.get_current_dir(), '豆瓣短评.csv')
    
    @staticmethod
    def get_log_dir():
        """获取日志目录"""
        return os.path.join(Config.get_current_dir(), 'logs')
    
    @staticmethod
    def get_static_dir():
        """获取静态文件目录"""
        return os.path.join(Config.get_current_dir(), 'static')
    
    # 爬虫配置
    MAX_PAGES = 50
    DEFAULT_WAIT_TIME = 2
    
    # 百度API配置
    BAIDU_API_KEY = 'ZllqfGQrCtufKKEVwKZl7qhV'
    BAIDU_SECRET_KEY = 'gLUrIcrSSt2Et8bJx9nyVqZL1YV4tjGX'
    BAIDU_TOKEN_URL = 'https://aip.baidubce.com/oauth/2.0/token'
    BAIDU_SENTIMENT_URL = 'https://aip.baidubce.com/rpc/2.0/nlp/v1/sentiment_classify'

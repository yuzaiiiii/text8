"""
日志管理模块
负责统一管理项目的日志功能，避免重复代码
"""
import logging
import os
from logging.handlers import RotatingFileHandler
from core.config import Config


class LoggerManager:
    """
    日志管理类
    单例模式，确保全局只有一个日志实例
    """
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if LoggerManager._initialized:
            return
        
        self.logger = None
        self._setup_logging()
        LoggerManager._initialized = True
    
    def _setup_logging(self):
        """
        设置日志系统
        """
        log_dir = Config.get_log_dir()
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        log_file = os.path.join(log_dir, 'app.log')
        
        # 创建日志记录器
        self.logger = logging.getLogger('movie_crawler')
        self.logger.setLevel(logging.INFO)
        
        # 避免重复添加处理器
        if self.logger.handlers:
            return
        
        # 创建文件处理器
        file_handler = RotatingFileHandler(
            log_file, maxBytes=1024 * 1024 * 5, backupCount=5, encoding='utf-8'
        )
        file_handler.setLevel(logging.INFO)
        
        # 创建控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # 创建格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # 添加处理器到记录器
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
        self.logger.info("日志系统初始化完成")
    
    def get_logger(self):
        """
        获取日志实例
        """
        return self.logger
    
    def info(self, message):
        """记录INFO级别日志"""
        if self.logger:
            self.logger.info(message)
    
    def error(self, message):
        """记录ERROR级别日志"""
        if self.logger:
            self.logger.error(message)
    
    def warning(self, message):
        """记录WARNING级别日志"""
        if self.logger:
            self.logger.warning(message)
    
    def debug(self, message):
        """记录DEBUG级别日志"""
        if self.logger:
            self.logger.debug(message)


# 全局日志实例
logger_manager = LoggerManager()
logger = logger_manager.get_logger()

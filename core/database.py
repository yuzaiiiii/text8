"""
数据库管理模块
负责统一管理数据库连接和操作，避免重复代码和资源泄露
"""
import re
from mysql.connector import Error
import mysql.connector
from core.config import Config
from core.logger import logger


class DatabaseManager:
    """
    数据库管理类
    负责管理数据库连接和操作，使用连接池模式避免资源泄露
    """
    
    def __init__(self, db_config=None):
        """
        初始化数据库管理器
        :param db_config: 数据库配置字典，默认为Config.DB_CONFIG
        """
        self.db_config = db_config or Config.DB_CONFIG
        self.connection = None
        self._lock = None
    
    def get_connection(self):
        """
        获取数据库连接
        :return: 数据库连接对象
        """
        try:
            if self.connection is None or not self.connection.is_connected():
                self.connection = mysql.connector.connect(**self.db_config)
                logger.info(f"成功连接到数据库: {self.db_config.get('database', 'default')}")
            return self.connection
        except Error as e:
            logger.error(f"数据库连接错误: {e}")
            return None
    
    def close_connection(self):
        """
        关闭数据库连接
        """
        if self.connection and self.connection.is_connected():
            self.connection.close()
            self.connection = None
            logger.info("数据库连接已关闭")
    
    def execute_query(self, query, params=None):
        """
        执行SQL查询
        :param query: SQL查询语句
        :param params: 查询参数
        :return: 查询结果
        """
        connection = self.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            connection.commit()
            logger.info("查询执行成功")
            return cursor
        except Error as e:
            logger.error(f"查询执行错误: {e}")
            return None
    
    def fetch_all(self, query, params=None):
        """
        获取所有查询结果
        :param query: SQL查询语句
        :param params: 查询参数
        :return: 所有结果
        """
        cursor = self.execute_query(query, params)
        if cursor:
            result = cursor.fetchall()
            cursor.close()
            return result
        return None
    
    def fetch_one(self, query, params=None):
        """
        获取单个查询结果
        :param query: SQL查询语句
        :param params: 查询参数
        :return: 单个结果
        """
        cursor = self.execute_query(query, params)
        if cursor:
            result = cursor.fetchone()
            cursor.close()
            return result
        return None
    
    def insert_data(self, table_name, data):
        """
        批量插入数据
        :param table_name: 表名
        :param data: 数据列表，每个元素为字典
        """
        if not data:
            logger.warning("数据为空，无需插入数据库")
            return
        
        try:
            connection = self.get_connection()
            if not connection:
                return
            
            cursor = connection.cursor()
            # 获取列名
            columns = ', '.join(data[0].keys())
            # 创建占位符
            placeholders = ', '.join(['%s'] * len(data[0]))
            
            # 创建插入语句
            insert_query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
            
            # 准备数据
            values = [tuple(row.values()) for row in data]
            
            # 执行插入
            cursor.executemany(insert_query, values)
            connection.commit()
            cursor.close()
            logger.info(f"成功插入 {len(data)} 条数据到 {table_name}")
        except Error as e:
            logger.error(f"插入数据错误: {e}")
            if data:
                logger.error(f"错误数据示例: {data[0]}")
    
    def create_database(self, db_name):
        """
        创建数据库
        :param db_name: 数据库名称
        """
        try:
            # 连接到MySQL服务器，不指定数据库
            temp_config = self.db_config.copy()
            temp_config.pop('database', None)
            temp_connection = mysql.connector.connect(**temp_config)
            cursor = temp_connection.cursor()
            
            create_query = f"CREATE DATABASE IF NOT EXISTS {db_name}"
            cursor.execute(create_query)
            temp_connection.commit()
            cursor.close()
            temp_connection.close()
            logger.info(f"数据库 {db_name} 创建成功")
        except Error as e:
            logger.error(f"创建数据库错误: {e}")
    
    def create_movie_table(self, movie_name):
        """
        创建电影评论表
        :param movie_name: 电影名称
        :return: 表名
        """
        # 清理表名中的特殊字符
        safe_movie_name = re.sub(r'[^\w\s]', '', movie_name).replace(' ', '_')[:50]
        table_name = f"reviews_{safe_movie_name}"
        
        create_table_query = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
          id INT AUTO_INCREMENT PRIMARY KEY,
          movie_name VARCHAR(255) NOT NULL,
          release_year VARCHAR(50) NOT NULL,
          total_score VARCHAR(50) NOT NULL,
          number_of_evaluators VARCHAR(50) NOT NULL,
          user_score VARCHAR(50) NOT NULL,
          comment_content TEXT NOT NULL,
          comment_time VARCHAR(50) NOT NULL,
          sentiment VARCHAR(10) NOT NULL,
          emotional_score FLOAT NOT NULL
        ) ENGINE = InnoDB;
        """
        
        self.execute_query(create_table_query)
        logger.info(f"创建表: {table_name}")
        return table_name


# 应用数据库管理器实例
app_db_manager = DatabaseManager(Config.DB_CONFIG)
# 爬虫数据库管理器实例
crawler_db_manager = DatabaseManager(Config.CRAWLER_DB_CONFIG)

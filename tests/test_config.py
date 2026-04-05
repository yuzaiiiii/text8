"""
配置模块测试
"""
import os
import sys
import unittest

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.config import Config


class TestConfig(unittest.TestCase):
    """配置模块测试类"""

    def test_db_config(self):
        """测试数据库配置"""
        self.assertIn('host', Config.DB_CONFIG)
        self.assertIn('user', Config.DB_CONFIG)
        self.assertIn('password', Config.DB_CONFIG)
        self.assertIn('database', Config.DB_CONFIG)

    def test_crawler_db_config(self):
        """测试爬虫数据库配置"""
        self.assertIn('host', Config.CRAWLER_DB_CONFIG)
        self.assertIn('user', Config.CRAWLER_DB_CONFIG)
        self.assertIn('password', Config.CRAWLER_DB_CONFIG)
        self.assertIn('database', Config.CRAWLER_DB_CONFIG)

    def test_get_current_dir(self):
        """测试获取当前目录"""
        current_dir = Config.get_current_dir()
        self.assertTrue(os.path.exists(current_dir))

    def test_get_font_path(self):
        """测试获取字体路径"""
        font_path = Config.get_font_path()
        self.assertIn('simhei.ttf', font_path)

    def test_get_stop_words_path(self):
        """测试获取停用词路径"""
        stop_words_path = Config.get_stop_words_path()
        self.assertIn('STOP_WORDS.txt', stop_words_path)

    def test_get_output_csv_path(self):
        """测试获取输出CSV路径"""
        csv_path = Config.get_output_csv_path()
        self.assertIn('豆瓣短评.csv', csv_path)

    def test_get_log_dir(self):
        """测试获取日志目录"""
        log_dir = Config.get_log_dir()
        self.assertIn('logs', log_dir)

    def test_get_static_dir(self):
        """测试获取静态文件目录"""
        static_dir = Config.get_static_dir()
        self.assertIn('static', static_dir)

    def test_max_pages(self):
        """测试最大页数配置"""
        self.assertEqual(Config.MAX_PAGES, 50)

    def test_default_wait_time(self):
        """测试默认等待时间配置"""
        self.assertEqual(Config.DEFAULT_WAIT_TIME, 2)


if __name__ == '__main__':
    unittest.main()

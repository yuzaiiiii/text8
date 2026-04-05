"""
文本处理模块测试
"""
import os
import sys
import unittest

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.text_processing import TextProcessor


class TestTextProcessor(unittest.TestCase):
    """文本处理模块测试类"""

    def setUp(self):
        """测试前的准备工作"""
        self.processor = TextProcessor()

    def test_clean_text_basic(self):
        """测试基本文本清理"""
        text = "这是一个测试文本！包含标点符号。"
        result = self.processor.clean_text(text)
        self.assertNotIn('！', result)
        self.assertNotIn('。', result)

    def test_clean_text_html(self):
        """测试HTML标签清理"""
        text = "<p>这是一个测试</p>"
        result = self.processor.clean_text(text)
        self.assertNotIn('<p>', result)
        self.assertNotIn('</p>', result)

    def test_clean_text_numbers(self):
        """测试数字清理"""
        text = "这是123个测试"
        result = self.processor.clean_text(text)
        self.assertNotIn('123', result)

    def test_clean_text_empty(self):
        """测试空文本处理"""
        result = self.processor.clean_text("")
        self.assertEqual(result, "")

    def test_tokenize_and_remove_stopwords(self):
        """测试分词和停用词过滤"""
        text = "这是一个测试文本"
        result = self.processor.tokenize_and_remove_stopwords(text)
        self.assertIsInstance(result, str)

    def test_tokenize_and_remove_stopwords_empty(self):
        """测试空文本分词"""
        result = self.processor.tokenize_and_remove_stopwords("")
        self.assertEqual(result, "")

    def test_process_text(self):
        """测试完整文本处理"""
        text = "<p>这是123个测试文本！</p>"
        result = self.processor.process_text(text)
        self.assertIsInstance(result, str)
        self.assertNotIn('<p>', result)
        self.assertNotIn('123', result)


if __name__ == '__main__':
    unittest.main()

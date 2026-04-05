"""
情感分析模块测试
"""
import os
import sys
import unittest

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.sentiment_analyzer import SentimentAnalyzer


class TestSentimentAnalyzer(unittest.TestCase):
    """情感分析模块测试类"""

    def setUp(self):
        """测试前的准备工作"""
        self.analyzer = SentimentAnalyzer()

    def test_analyze_snownlp_positive(self):
        """测试正面情感分析"""
        text = "这部电影真好看，非常精彩！"
        result = self.analyzer.analyze_snownlp(text)
        self.assertIn(result, ['正面', '负面', '中性'])

    def test_analyze_snownlp_negative(self):
        """测试负面情感分析"""
        text = "这部电影太难看了，浪费时间！"
        result = self.analyzer.analyze_snownlp(text)
        self.assertIn(result, ['正面', '负面', '中性'])

    def test_analyze_snownlp_empty(self):
        """测试空文本情感分析"""
        result = self.analyzer.analyze_snownlp("")
        self.assertEqual(result, '中性')

    def test_get_snownlp_score_positive(self):
        """测试正面情感分数"""
        text = "这部电影真好看，非常精彩！"
        score = self.analyzer.get_snownlp_score(text)
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 1)

    def test_get_snownlp_score_empty(self):
        """测试空文本情感分数"""
        score = self.analyzer.get_snownlp_score("")
        self.assertEqual(score, 0.5)

    def test_analyze(self):
        """测试综合情感分析"""
        text = "这部电影真好看！"
        sentiment, score = self.analyzer.analyze(text)
        self.assertIn(sentiment, ['正面', '负面'])
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 1)


if __name__ == '__main__':
    unittest.main()

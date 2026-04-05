import unittest
import os
import pandas as pd
from app import (
    clean_text, tokenize_and_remove_stopwords, analyze_sentiment,
    generate_wordcloud, plot_sentiment_distribution, plot_user_rating_distribution,
    plot_comment_time_trend, plot_emotional_score_distribution, plot_word_frequency_bar,
    load_stop_words
)

class TestCrawler(unittest.TestCase):
    """测试爬虫相关功能"""
    
    def setUp(self):
        """设置测试环境"""
        self.test_comment = "这部电影非常好看，演员表现出色，剧情紧凑，强烈推荐！"
        self.test_stop_words = load_stop_words('STOP_WORDS.txt')
        
        # 创建测试数据
        self.test_data = [
            {
                'movie_name': '测试电影',
                'release_year': '2023',
                'total_score': '8.5分',
                'number_of_evaluators': '1000人已评价',
                'user_score': '力荐',
                'comment_content': '这部电影非常好看，演员表现出色，剧情紧凑，强烈推荐！',
                'comment_time': '2023-01-01 12:00:00',
                'sentiment': '正面',
                'emotional_score': 0.9
            },
            {
                'movie_name': '测试电影',
                'release_year': '2023',
                'total_score': '8.5分',
                'number_of_evaluators': '1000人已评价',
                'user_score': '较差',
                'comment_content': '这部电影太无聊了，剧情拖沓，演员表现一般',
                'comment_time': '2023-01-02 13:00:00',
                'sentiment': '负面',
                'emotional_score': 0.2
            },
            {
                'movie_name': '测试电影',
                'release_year': '2023',
                'total_score': '8.5分',
                'number_of_evaluators': '1000人已评价',
                'user_score': '还行',
                'comment_content': '电影还可以，中规中矩，没有特别出彩的地方',
                'comment_time': '2023-01-03 14:00:00',
                'sentiment': '中性',
                'emotional_score': 0.5
            }
        ]
        self.test_df = pd.DataFrame(self.test_data)
    
    def test_clean_text(self):
        """测试文本清理功能"""
        test_text = '<p>这部电影非常好看！123</p>'
        cleaned = clean_text(test_text)
        self.assertEqual(cleaned, '这部电影非常好看')
    
    def test_tokenize_and_remove_stopwords(self):
        """测试分词和停用词移除功能"""
        test_text = '这部电影非常好看，演员表现出色'
        tokenized = tokenize_and_remove_stopwords(test_text, self.test_stop_words)
        self.assertIn('好看', tokenized)
        self.assertIn('表现', tokenized)
        self.assertIn('出色', tokenized)
        self.assertNotIn('电影', tokenized)  # 电影是停用词
        self.assertNotIn('演员', tokenized)  # 演员是停用词
    
    def test_analyze_sentiment(self):
        """测试情感分析功能"""
        positive_comment = '这部电影非常好看，强烈推荐！'
        negative_comment = '这部电影太无聊了，不推荐'
        
        positive_result, positive_score = analyze_sentiment(positive_comment)
        negative_result, negative_score = analyze_sentiment(negative_comment)
        
        self.assertEqual(positive_result, '正面')
        self.assertEqual(negative_result, '负面')
        self.assertGreater(positive_score, 0.5)
        self.assertLess(negative_score, 0.5)
    
    def test_generate_wordcloud(self):
        """测试词云生成功能"""
        test_text = '这部电影非常好看 演员表现出色 剧情紧凑 强烈推荐'
        output_file = 'static/test_wordcloud.png'
        
        generate_wordcloud(test_text, output_file)
        self.assertTrue(os.path.exists(output_file))
        
        # 清理测试文件
        if os.path.exists(output_file):
            os.remove(output_file)
    
    def test_plot_sentiment_distribution(self):
        """测试情感分布图表生成功能"""
        output_file = 'static/情感倾向分布饼图.png'
        
        plot_sentiment_distribution(self.test_df)
        self.assertTrue(os.path.exists(output_file))
        
        # 清理测试文件
        if os.path.exists(output_file):
            os.remove(output_file)
    
    def test_plot_user_rating_distribution(self):
        """测试用户评分分布图表生成功能"""
        output_file = 'static/用户评分分布柱状图.png'
        
        plot_user_rating_distribution(self.test_df)
        self.assertTrue(os.path.exists(output_file))
        
        # 清理测试文件
        if os.path.exists(output_file):
            os.remove(output_file)
    
    def test_plot_comment_time_trend(self):
        """测试评论时间趋势图表生成功能"""
        output_file = 'static/评论时间趋势图.png'
        
        plot_comment_time_trend(self.test_df)
        self.assertTrue(os.path.exists(output_file))
        
        # 清理测试文件
        if os.path.exists(output_file):
            os.remove(output_file)
    
    def test_plot_emotional_score_distribution(self):
        """测试情感评分分布图表生成功能"""
        output_file = 'static/情感评分分布直方图.png'
        
        plot_emotional_score_distribution(self.test_df)
        self.assertTrue(os.path.exists(output_file))
        
        # 清理测试文件
        if os.path.exists(output_file):
            os.remove(output_file)
    
    def test_plot_word_frequency_bar(self):
        """测试词频条形图生成功能"""
        test_text = '这部电影非常好看 演员表现出色 剧情紧凑 强烈推荐 电影好看 演员出色'
        output_file = 'static/高频词TOP20条形图.png'
        
        plot_word_frequency_bar(test_text)
        self.assertTrue(os.path.exists(output_file))
        
        # 清理测试文件
        if os.path.exists(output_file):
            os.remove(output_file)

if __name__ == '__main__':
    unittest.main()

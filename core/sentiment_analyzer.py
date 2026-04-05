"""
情感分析模块
负责使用SnowNLP和百度API进行情感分析
"""
import json
import requests
from snownlp import SnowNLP
from core.config import Config
from core.logger import logger


class SentimentAnalyzer:
    """
    情感分析类
    提供多种情感分析方法
    """
    
    def __init__(self):
        """
        初始化情感分析器
        """
        self.baidu_token = None
        self._get_baidu_token()
    
    def _get_baidu_token(self):
        """
        获取百度API的访问令牌
        """
        try:
            url = f"{Config.BAIDU_TOKEN_URL}?grant_type=client_credentials&client_id={Config.BAIDU_API_KEY}&client_secret={Config.BAIDU_SECRET_KEY}"
            headers = {'Content-Type': 'application/json', 'Accept': 'application/json'}
            
            response = requests.post(url, headers=headers, timeout=10)
            response.raise_for_status()
            token_data = response.json()
            self.baidu_token = token_data.get('access_token', '')
            if self.baidu_token:
                logger.info("成功获取百度API token")
            else:
                logger.warning("百度API token获取失败")
        except Exception as e:
            logger.error(f"获取百度API token失败: {e}")
            self.baidu_token = ''
    
    def analyze_snownlp(self, text):
        """
        使用SnowNLP进行情感分析
        :param text: 待分析文本
        :return: 情感结果（'正面'/'负面'/'中性'）
        """
        try:
            if not text:
                return '中性'
            
            s = SnowNLP(text)
            sentiment_score = s.sentiments
            return '正面' if sentiment_score >= 0.5 else '负面'
        except Exception as e:
            logger.error(f"SnowNLP情感分析失败: {e}")
            return '中性'
    
    def get_snownlp_score(self, text):
        """
        使用SnowNLP获取情感分数
        :param text: 待分析文本
        :return: 情感分数（0-1）
        """
        try:
            if not text:
                return 0.5
            
            s = SnowNLP(text)
            return s.sentiments
        except Exception as e:
            logger.error(f"SnowNLP情感分数获取失败: {e}")
            return 0.5
    
    def analyze_baidu(self, text):
        """
        使用百度API进行情感分析
        :param text: 待分析文本
        :return: 情感分数（0-1）
        """
        if not self.baidu_token:
            logger.warning("百度API token无效，使用默认值")
            return 0.5
        
        try:
            url = f"{Config.BAIDU_SENTIMENT_URL}?charset=UTF-8&access_token={self.baidu_token}"
            payload = json.dumps({"text": text})
            headers = {'Content-Type': 'application/json'}
            
            response = requests.post(url, data=payload, headers=headers, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            if 'items' in result and result['items']:
                return result['items'][0]['positive_prob']
            else:
                logger.warning(f"百度API情感分析返回异常: {result}")
                return 0.5
        except Exception as e:
            logger.error(f"百度API情感分析请求失败: {e}")
            return 0.5
    
    def analyze(self, text, use_baidu=False):
        """
        综合情感分析
        :param text: 待分析文本
        :param use_baidu: 是否使用百度API
        :return: 情感结果和分数
        """
        sentiment = self.analyze_snownlp(text)
        score = self.get_snownlp_score(text)
        
        if use_baidu and self.baidu_token:
            baidu_score = self.analyze_baidu(text)
            # 加权平均
            score = 0.7 * score + 0.3 * baidu_score
            sentiment = '正面' if score >= 0.5 else '负面'
        
        return sentiment, score


# 全局情感分析器实例
sentiment_analyzer = SentimentAnalyzer()

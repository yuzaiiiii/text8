"""
文本处理模块
负责文本的清理、分词、停用词过滤等操作
"""
import re
import os
import jieba
from core.config import Config
from core.logger import logger


class TextProcessor:
    """
    文本处理类
    提供文本处理相关的功能
    """
    
    def __init__(self, stop_words_file=None):
        """
        初始化文本处理器
        :param stop_words_file: 停用词文件路径
        """
        self.stop_words_file = stop_words_file or Config.get_stop_words_path()
        self.stop_words = self._load_stop_words()
    
    def _load_stop_words(self):
        """
        加载停用词库
        :return: 停用词集合
        """
        try:
            if not os.path.exists(self.stop_words_file):
                logger.error(f"停用词库文件未找到: {self.stop_words_file}")
                return set()
            
            with open(self.stop_words_file, 'r', encoding='utf-8') as f:
                stopwords = set([line.strip() for line in f.readlines()])
                logger.info(f"加载了 {len(stopwords)} 个停用词")
                return stopwords
        except Exception as e:
            logger.error(f"加载停用词库时发生错误: {e}")
            return set()
    
    def clean_text(self, text):
        """
        清理文本数据
        :param text: 原始文本
        :return: 清理后的文本
        """
        try:
            if not text:
                return ""
            
            # 去除HTML标签
            text = re.sub(r'<[^>]+>', '', text)
            # 去除特殊字符和标点符号
            text = re.sub(r'[^\w\s]', '', text)
            # 去除多余空白字符
            text = re.sub(r'\s+', ' ', text).strip()
            # 转换为小写
            text = text.lower()
            # 去除数字
            text = re.sub(r'\d+', '', text)
            return text
        except Exception as e:
            logger.error(f"文本清理错误: {e}")
            return text if text else ""
    
    def tokenize_and_remove_stopwords(self, text):
        """
        分词并去除停用词
        :param text: 原始文本
        :return: 处理后的文本
        """
        try:
            if not text:
                return ""
            
            words = jieba.lcut(text)
            filtered_words = [word for word in words 
                            if word not in self.stop_words and len(word) > 1]
            return ' '.join(filtered_words)
        except Exception as e:
            logger.error(f"分词错误: {e}")
            return text if text else ""
    
    def process_text(self, text):
        """
        完整的文本处理流程
        :param text: 原始文本
        :return: 处理后的文本
        """
        cleaned = self.clean_text(text)
        tokenized = self.tokenize_and_remove_stopwords(cleaned)
        return tokenized


# 全局文本处理器实例
text_processor = TextProcessor()

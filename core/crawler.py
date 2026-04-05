"""
爬虫模块
负责豆瓣电影评论的爬取功能
"""
import datetime
import threading
from DrissionPage import ChromiumPage
from core.config import Config
from core.logger import logger
from core.text_processing import text_processor
from core.sentiment_analyzer import sentiment_analyzer
from core.database import crawler_db_manager


class MovieCrawler:
    """
    电影爬虫类
    负责爬取豆瓣电影评论
    """
    
    def __init__(self):
        """
        初始化爬虫
        """
        self.browser = None
        self.current_movie_name = ""
        self._lock = threading.Lock()
    
    def _init_browser(self):
        """
        初始化浏览器
        """
        try:
            self.browser = ChromiumPage()
            logger.info("浏览器初始化成功")
            return True
        except Exception as e:
            logger.error(f"浏览器初始化失败: {e}")
            return False
    
    def _close_browser(self):
        """
        关闭浏览器
        """
        if self.browser:
            try:
                self.browser.quit()
                logger.info("浏览器已关闭")
            except Exception as e:
                logger.error(f"关闭浏览器失败: {e}")
            finally:
                self.browser = None
    
    def _extract_movie_id(self, url):
        """
        从URL中提取电影ID
        :param url: 电影URL
        :return: 电影ID
        """
        try:
            parts = url.split('/')
            subject_index = parts.index('subject') if 'subject' in parts else -1
            
            if subject_index != -1 and len(parts) > subject_index + 1:
                movie_id = parts[subject_index + 1].split('?')[0].split('/')[0]
                logger.info(f"提取的电影ID: {movie_id}")
                return movie_id
            else:
                logger.error("未找到有效的电影ID")
                return None
        except Exception as e:
            logger.error(f"提取电影ID失败: {e}")
            return None
    
    def _process_comment(self, comment_element):
        """
        处理单个评论
        :param comment_element: 评论元素
        :return: 处理后的评论数据
        """
        try:
            comment_data = {}
            
            # 获取评论内容
            comment_content = comment_element.ele('@class=comment-content').text
            logger.debug(f"评论内容: {comment_content[:30]}...")
            
            # 获取用户评分
            try:
                user_rating = comment_element.ele('@class^=allstar', timeout=1).attr('title')
            except:
                user_rating = '未评'
            
            # 获取评论时间
            try:
                comment_time = comment_element.ele('@class=comment-time', timeout=1).text
            except:
                comment_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 处理文本
            cleaned_content = text_processor.clean_text(comment_content)
            tokenized_content = text_processor.tokenize_and_remove_stopwords(cleaned_content)
            
            # 情感分析
            sentiment, emotional_score = sentiment_analyzer.analyze(tokenized_content)
            
            comment_data = {
                'comment_content': tokenized_content,
                'user_score': user_rating,
                'comment_time': comment_time,
                'sentiment': sentiment,
                'emotional_score': emotional_score
            }
            
            return comment_data
        except Exception as e:
            logger.error(f"处理评论失败: {e}")
            return None
    
    def crawl(self, movie_url, num_pages):
        """
        爬取电影评论
        :param movie_url: 电影URL
        :param num_pages: 爬取页数
        :return: 评论数据列表
        """
        comments_list = []
        all_comments = ""
        
        if not self._init_browser():
            return comments_list, all_comments
        
        try:
            # 访问电影页面
            self.browser.get(movie_url)
            self.browser.wait(Config.DEFAULT_WAIT_TIME)
            logger.info("页面加载完成")
            
            # 获取电影信息
            try:
                movie_name = self.browser.ele('x://*[@id="content"]/h1/span[1]').text
                movie_year = self.browser.ele('x://*[@id="content"]/h1/span[2]').text
                logger.info(f'电影名称: {movie_name} ({movie_year})')
                self.current_movie_name = f"{movie_name} ({movie_year})"
            except Exception as e:
                logger.error(f"获取电影信息失败: {e}")
                movie_name = "未知电影"
                movie_year = "未知年份"
                self.current_movie_name = "未知电影"
            
            # 获取豆瓣评分
            try:
                movie_score = self.browser.ele('x://*[@id="interest_sectl"]/div[1]/div[2]/strong').text
                logger.info(f'豆瓣评分: {movie_score}')
            except Exception as e:
                logger.error(f"获取豆瓣评分失败: {e}")
                movie_score = "N/A"
            
            # 获取评价人数
            try:
                evaluators_count = self.browser.ele('x://*[@id="interest_sectl"]/div[1]/div[2]/div/div[2]/a/span').text
                logger.info(f'评价人数: {evaluators_count}')
            except Exception as e:
                logger.error(f"获取评价人数失败: {e}")
                evaluators_count = "N/A"
            
            # 获取电影ID
            movie_id = self._extract_movie_id(movie_url)
            
            if movie_id:
                for i in range(num_pages):
                    try:
                        start = i * 20
                        page_url = f'https://movie.douban.com/subject/{movie_id}/comments?start={start}&limit=20&status=P&sort=new_score'
                        logger.info(f"爬取页面: {page_url}")
                        
                        self.browser.get(page_url)
                        self.browser.wait(Config.DEFAULT_WAIT_TIME)
                        
                        comments = self.browser.eles('@class=comment')
                        logger.info(f"找到 {len(comments)} 条评论")
                        
                        for comment_element in comments:
                            comment_data = self._process_comment(comment_element)
                            if comment_data:
                                comment_data['movie_name'] = movie_name
                                comment_data['release_year'] = movie_year
                                comment_data['total_score'] = f"{movie_score}分"
                                comment_data['number_of_evaluators'] = f"{evaluators_count}人已评价"
                                comments_list.append(comment_data)
                                all_comments += comment_data['comment_content'] + ' '
                    except Exception as e:
                        logger.error(f"处理第 {i + 1} 页时出错: {e}")
                        continue
        finally:
            self._close_browser()
        
        logger.info(f"爬取完成，共获取 {len(comments_list)} 条评论")
        return comments_list, all_comments
    
    def save_to_database(self, comments_list, movie_name):
        """
        保存评论数据到数据库
        :param comments_list: 评论数据列表
        :param movie_name: 电影名称
        """
        if not comments_list:
            logger.warning("没有评论数据需要保存")
            return
        
        try:
            # 创建数据库
            crawler_db_manager.create_database(Config.CRAWLER_DB_CONFIG['database'])
            
            # 重新连接到数据库
            crawler_db_manager.db_config = Config.CRAWLER_DB_CONFIG
            crawler_db_manager.close_connection()
            
            # 创建表
            table_name = crawler_db_manager.create_movie_table(movie_name)
            
            # 插入数据
            crawler_db_manager.insert_data(table_name, comments_list)
            
            logger.info(f"数据已保存到数据库表 {table_name}")
        except Exception as e:
            logger.error(f"保存数据到数据库失败: {e}")
        finally:
            crawler_db_manager.close_connection()
    
    def get_current_movie_name(self):
        """
        获取当前电影名称
        :return: 电影名称
        """
        with self._lock:
            return self.current_movie_name


# 全局爬虫实例
movie_crawler = MovieCrawler()

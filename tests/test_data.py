"""
测试数据
包含用于测试的样本数据
"""

# 样本评论数据
SAMPLE_COMMENTS = [
    {
        'movie_name': '测试电影',
        'release_year': '2024',
        'total_score': '9.0分',
        'number_of_evaluators': '10000人已评价',
        'user_score': '力荐',
        'comment_content': '这部电影真的太精彩了！剧情紧凑，演员演技出色，画面也很美。强烈推荐大家观看！',
        'comment_time': '2024-01-15 10:30:00',
        'sentiment': '正面',
        'emotional_score': 0.95
    },
    {
        'movie_name': '测试电影',
        'release_year': '2024',
        'total_score': '9.0分',
        'number_of_evaluators': '10000人已评价',
        'user_score': '推荐',
        'comment_content': '整体还不错，有些地方稍微拖沓了一点，但总体是值得一看的。',
        'comment_time': '2024-01-14 15:20:00',
        'sentiment': '正面',
        'emotional_score': 0.75
    },
    {
        'movie_name': '测试电影',
        'release_year': '2024',
        'total_score': '9.0分',
        'number_of_evaluators': '10000人已评价',
        'user_score': '还行',
        'comment_content': '一般般吧，没有特别出彩的地方，但也不算太差。',
        'comment_time': '2024-01-13 09:45:00',
        'sentiment': '负面',
        'emotional_score': 0.45
    },
    {
        'movie_name': '测试电影',
        'release_year': '2024',
        'total_score': '9.0分',
        'number_of_evaluators': '10000人已评价',
        'user_score': '较差',
        'comment_content': '剧情混乱，演员演技尴尬，完全看不懂在讲什么。',
        'comment_time': '2024-01-12 20:10:00',
        'sentiment': '负面',
        'emotional_score': 0.25
    },
    {
        'movie_name': '测试电影',
        'release_year': '2024',
        'total_score': '9.0分',
        'number_of_evaluators': '10000人已评价',
        'user_score': '很差',
        'comment_content': '浪费时间和金钱，太糟糕了！',
        'comment_time': '2024-01-11 14:30:00',
        'sentiment': '负面',
        'emotional_score': 0.15
    }
]

# 样本文本数据
SAMPLE_TEXTS = [
    "这部电影真的太精彩了！剧情紧凑，演员演技出色，画面也很美。强烈推荐大家观看！",
    "整体还不错，有些地方稍微拖沓了一点，但总体是值得一看的。",
    "一般般吧，没有特别出彩的地方，但也不算太差。",
    "剧情混乱，演员演技尴尬，完全看不懂在讲什么。",
    "浪费时间和金钱，太糟糕了！",
    "特效很炫酷，视觉效果很棒！",
    "音乐很好听，配合剧情很有感觉。",
    "节奏太慢了，看得我都快睡着了。",
    "结局很意外，没想到会是这样。",
    "值得二刷，细节很丰富。"
]

# 样本电影URL
SAMPLE_MOVIE_URL = "https://movie.douban.com/subject/12345678/"

# 测试配置
TEST_CONFIG = {
    'test_db': {
        'host': 'localhost',
        'user': 'root',
        'password': '123456',
        'database': 'test_movie_crawler'
    },
    'test_pages': 2,
    'test_output_dir': 'tests/output'
}

"""
应用配置
"""
import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# Flask配置
SECRET_KEY = os.getenv('SECRET_KEY', '028348')
FLASK_ENV = os.getenv('FLASK_ENV', 'development')

# 数据库配置
MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
MYSQL_USER = os.getenv('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '028348')
MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'hospital_sales')
SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}?charset=utf8mb4'
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Redis配置
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
REDIS_DB = int(os.getenv('REDIS_DB', 0))
REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', None)

# Qwen模型配置
QWEN_MODEL_PATH = os.getenv('QWEN_MODEL_PATH', r'C:\Users\lenovo\.cache\modelscope\hub\models\qwen\Qwen-1_8B-Chat')
QWEN_DEVICE = os.getenv('QWEN_DEVICE', 'cpu')

# 嵌入模型配置
EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'paraphrase-multilingual-MiniLM-L12-v2')

# AI模型配置
MODEL_DIR = BASE_DIR / 'models'
CACHE_DIR = BASE_DIR / 'cache'

# DeepSeek API配置
DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY', '')
DEEPSEEK_API_URL = os.getenv('DEEPSEEK_API_URL', 'https://api.deepseek.com/v1/chat/completions')
DEEPSEEK_MODEL = os.getenv('DEEPSEEK_MODEL', 'deepseek-chat')

# 日志配置
LOG_DIR = BASE_DIR / 'logs'
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# 创建必要的目录
LOG_DIR.mkdir(exist_ok=True)
MODEL_DIR.mkdir(exist_ok=True)
CACHE_DIR.mkdir(exist_ok=True)

class Config:
    SECRET_KEY = SECRET_KEY
    FLASK_ENV = FLASK_ENV
    SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI
    SQLALCHEMY_TRACK_MODIFICATIONS = SQLALCHEMY_TRACK_MODIFICATIONS
    REDIS_HOST = REDIS_HOST
    REDIS_PORT = REDIS_PORT
    REDIS_DB = REDIS_DB
    REDIS_PASSWORD = REDIS_PASSWORD
    QWEN_MODEL_PATH = QWEN_MODEL_PATH
    QWEN_DEVICE = QWEN_DEVICE
    EMBEDDING_MODEL = EMBEDDING_MODEL
    MODEL_DIR = MODEL_DIR
    CACHE_DIR = CACHE_DIR
    LOG_DIR = LOG_DIR
    LOG_LEVEL = LOG_LEVEL
    DEEPSEEK_API_KEY = DEEPSEEK_API_KEY
    DEEPSEEK_API_URL = DEEPSEEK_API_URL
    DEEPSEEK_MODEL = DEEPSEEK_MODEL

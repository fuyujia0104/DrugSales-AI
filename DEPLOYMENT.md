# 部署指南

本文档详细介绍如何将药品管理系统部署到生产环境。

## 目录

- [Docker部署](#docker部署)
- [传统部署](#传统部署)
- [性能优化](#性能优化)
- [监控与日志](#监控与日志)
- [安全配置](#安全配置)

## Docker部署

### 前置要求

- Docker 20.10+
- Docker Compose 2.0+
- 至少4GB可用内存
- 至少20GB可用磁盘空间

### 部署步骤

#### 1. 准备配置文件

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑配置文件
nano .env
```

关键配置项：

```env
# Flask配置
SECRET_KEY=your-very-secure-secret-key-here

# 数据库配置
MYSQL_HOST=mysql
MYSQL_PORT=3306
MYSQL_USER=drug_admin
MYSQL_PASSWORD=strong-password-here
MYSQL_DATABASE=hospital_sales

# Redis配置
REDIS_HOST=redis
REDIS_PORT=6379

# Qwen模型配置
QWEN_MODEL_PATH=/app/models/Qwen-1_8B-Chat
QWEN_DEVICE=cpu
```

#### 2. 凄备模型文件

将Qwen模型文件放到项目目录的 `models` 文件夹中：

```bash
mkdir -p models
# 复制模型文件到models目录
```

#### 3. 构建并启动服务

```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

#### 4. 初始化数据库

```bash
# 进入Flask容器
docker-compose exec flask-app bash

# 初始化数据库
python -c "from app import app, db; app.app_context().push(); db.create_all()"

# 导入初始数据
python sales_analysis_db.py
```

#### 5. 构建知识库

```bash
# 进入FastAPI容器
docker-compose exec fastapi-app bash

# 构建知识库
python build_rag_kb.py
```

#### 6. 验证部署

访问以下URL验证服务是否正常运行：

- Web应用：http://your-server-ip
- API文档：http://your-server-ip:8000/docs
- 健康检查：http://your-server-ip:8000/

## 传统部署

### 系统要求

- Ubuntu 20.04+ 或 CentOS 8+
- Python 3.9+
- MySQL 8.0+
- Redis 7.0+
- Nginx 1.18+

### 部署步骤

#### 1. 安装系统依赖

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y python3.9 python3-pip mysql-server redis-server nginx

# CentOS/RHEL
sudo yum install -y python39 python39-pip mysql-server redis nginx
```

#### 2. 安装Python依赖

```bash
pip3 install -r requirements.txt
```

#### 3. 配置MySQL

```bash
# 创建数据库
sudo mysql -u root -p
```

```sql
CREATE DATABASE hospital_sales CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'drug_admin'@'localhost' IDENTIFIED BY 'strong-password';
GRANT ALL PRIVILEGES ON hospital_sales.* TO 'drug_admin'@'localhost';
FLUSH PRIVILEGES;
```

#### 4. 配置Redis

编辑 `/etc/redis/redis.conf`：

```conf
bind 127.0.0.1
requirepass your-redis-password
```

重启Redis：

```bash
sudo systemctl restart redis
sudo systemctl enable redis
```

#### 5. 配置应用

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑配置
nano .env
```

#### 6. 初始化数据库

```bash
python app.py
# 访问 http://localhost:5000/init_db
```

#### 7. 构建知识库

```bash
python build_rag_kb.py
```

#### 8. 配置Nginx

创建配置文件 `/etc/nginx/sites-available/drug-management`：

```nginx
upstream flask_backend {
    server 127.0.0.1:5000;
}

upstream fastapi_backend {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name your-domain.com;

    # Flask应用
    location / {
        proxy_pass http://flask_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # FastAPI应用
    location /api/ {
        proxy_pass http://fastapi_backend/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # 静态文件
    location /static/ {
        alias /path/to/your/app/static/;
        expires 30d;
    }
}
```

启用配置：

```bash
sudo ln -s /etc/nginx/sites-available/drug-management /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

#### 9. 配置Systemd服务

创建Flask服务 `/etc/systemd/system/drug-flask.service`：

```ini
[Unit]
Description=Drug Management Flask Application
After=network.target mysql.service redis.service

[Service]
User=your-user
WorkingDirectory=/path/to/your/app
Environment="PATH=/path/to/your/venv/bin"
ExecStart=/path/to/your/venv/bin/python app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

创建FastAPI服务 `/etc/systemd/system/drug-fastapi.service`：

```ini
[Unit]
Description=Drug Management FastAPI Application
After=network.target mysql.service redis.service

[Service]
User=your-user
WorkingDirectory=/path/to/your/app
Environment="PATH=/path/to/your/venv/bin"
ExecStart=/path/to/your/venv/bin/uvicorn api:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl start drug-flask drug-fastapi
sudo systemctl enable drug-flask drug-fastapi
```

## 性能优化

### 数据库优化

1. 添加适当的索引：

```sql
CREATE INDEX idx_sales_product ON sales_data(product_name);
CREATE INDEX idx_sales_date ON sales_data(purchase_time);
CREATE INDEX idx_drugs_name ON drugs(name);
```

2. 配置MySQL缓存：

编辑 `/etc/mysql/mysql.conf.d/mysqld.cnf`：

```ini
[mysqld]
innodb_buffer_pool_size = 2G
query_cache_size = 64M
query_cache_limit = 2M
```

3. 定期优化表：

```bash
mysql -u drug_admin -p hospital_sales -e "OPTIMIZE TABLE sales_data, drugs, workers;"
```

### Redis优化

编辑 `/etc/redis/redis.conf`：

```conf
maxmemory 1gb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
```

### 应用优化

1. 启用Gzip压缩（Nginx）：

```nginx
gzip on;
gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
```

2. 配置静态文件缓存：

```nginx
location /static/ {
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

3. 使用工作进程：

```bash
# FastAPI使用多个worker
uvicorn api:app --workers 4 --host 0.0.0.0 --port 8000
```

## 监控与日志

### 日志管理

配置应用日志：

```python
# config.py
LOGGING_CONFIG = {
    'version': 1,
    'formatters': {
        'default': {
            'format': '[%(asctime)s] %(levelname)s in %(module)s: %(message)s',
        }
    },
    'handlers': {
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': 'logs/app.log',
            'maxBytes': 10485760,
            'backupCount': 10,
            'formatter': 'default',
        }
    },
    'root': {
        'level': 'INFO',
        'handlers': ['file']
    }
}
```

### 监控指标

关键监控指标：
- CPU使用率
- 内存使用率
- 数据库连接数
- Redis缓存命中率
- API响应时间
- 错误率

### 告警配置

建议配置以下告警：
- 服务不可用
- API错误率 > 5%
- 响应时间 > 1秒
- 数据库连接失败
- Redis连接失败

## 安全配置

### 基本安全措施

1. 使用强密码
2. 启用HTTPS（使用Let's Encrypt）
3. 配置防火墙
4. 定期更新系统
5. 限制数据库访问

### HTTPS配置

使用Certbot获取SSL证书：

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### 防火墙配置

```bash
# Ubuntu/Debian
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# CentOS/RHEL
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
```

## 备份策略

### 数据库备份

创建备份脚本 `backup_db.sh`：

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/mysql"
mkdir -p $BACKUP_DIR

mysqldump -u drug_admin -p hospital_sales | gzip > $BACKUP_DIR/hospital_sales_$DATE.sql.gz

# 保留最近7天的备份
find $BACKUP_DIR -name "hospital_sales_*.sql.gz" -mtime +7 -delete
```

添加到crontab：

```bash
0 2 * * * /path/to/backup_db.sh
```

### Redis备份

```bash
# 手动备份
redis-cli BGSAVE

# 自动备份到crontab
0 3 * * * redis-cli BGSAVE
```

## 故障排查

### 常见问题

1. **服务无法启动**
   - 检查端口占用
   - 查看日志文件
   - 验证配置文件

2. **数据库连接失败**
   - 验证数据库服务状态
   - 检查连接字符串
   - 验证用户权限

3. **模型加载失败**
   - 检查模型文件路径
   - 验证磁盘空间
   - 查看内存使用情况

### 日志位置

- Flask日志：`logs/flask.log`
- FastAPI日志：`logs/fastapi.log`
- Nginx日志：`/var/log/nginx/`
- MySQL日志：`/var/log/mysql/`
- Redis日志：`/var/log/redis/`

## 扩展部署

### 水平扩展

使用负载均衡器分发请求：

```nginx
upstream flask_backend {
    server 192.168.1.10:5000;
    server 192.168.1.11:5000;
    server 192.168.1.12:5000;
}
```

### 数据库集群

使用MySQL主从复制提高可用性：

1. 配置主服务器
2. 配置从服务器
3. 设置复制
4. 配置应用读写分离

## 总结

本指南涵盖了药品管理系统的完整部署流程，包括：

- Docker和传统部署方法
- 性能优化建议
- 监控和日志配置
- 安全措施
- 备份策略
- 故障排查

根据实际需求选择合适的部署方式，并定期维护和监控系统运行状态。

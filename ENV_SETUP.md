# 环境变量配置指南

## 概述

本项目使用环境变量来管理敏感配置信息，确保代码安全性和可移植性。

## 配置步骤

### 1. 复制环境变量模板

```bash
cp .env.example .env
```

### 2. 编辑.env文件

使用文本编辑器打开`.env`文件，填入实际的配置值：

#### Flask配置
```
FLASK_ENV=development  # 开发环境使用development，生产环境使用production
SECRET_KEY=your-secret-key-here  # 生成一个随机的密钥字符串
```

生成SECRET_KEY的方法：
```python
import secrets
print(secrets.token_hex(32))
```

#### 数据库配置
```
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your-mysql-password  # 替换为实际的MySQL密码
MYSQL_DATABASE=hospital_sales
```

#### Redis配置
```
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=  # 如果Redis没有设置密码，留空即可
```

#### DeepSeek API配置
```
DEEPSEEK_API_KEY=your-deepseek-api-key-here  # 替换为实际的DeepSeek API密钥
DEEPSEEK_API_URL=https://api.deepseek.com/v1/chat/completions
DEEPSEEK_MODEL=deepseek-chat
```

获取DeepSeek API密钥：
1. 访问 https://platform.deepseek.com/
2. 注册账号并登录
3. 在API Keys页面创建新的API密钥
4. 将密钥复制到.env文件中

#### Qwen模型配置（可选）
```
QWEN_MODEL_PATH=/path/to/qwen/model  # 替换为实际的模型路径
QWEN_DEVICE=cpu  # 使用CPU或cuda（如果支持GPU）
```

#### 日志配置
```
LOG_LEVEL=INFO  # 可选值：DEBUG, INFO, WARNING, ERROR, CRITICAL
```

### 3. 加载环境变量

项目使用`python-dotenv`库自动加载`.env`文件中的环境变量。确保在`requirements.txt`中包含：

```
python-dotenv>=1.0.0
```

### 4. 验证配置

启动应用前，验证环境变量是否正确加载：

```python
from config.settings import Config

print(f"SECRET_KEY: {Config.SECRET_KEY}")
print(f"DEEPSEEK_API_KEY: {Config.DEEPSEEK_API_KEY}")
print(f"MYSQL_HOST: {Config.MYSQL_HOST}")
```

## 安全注意事项

1. **永远不要将.env文件提交到Git仓库**
   - .env文件已在.gitignore中
   - 只提交.env.example作为模板

2. **定期更换密钥**
   - 定期更换SECRET_KEY和API密钥
   - 使用强密码生成器生成密钥

3. **生产环境配置**
   - 生产环境应使用环境变量而非.env文件
   - 使用密钥管理服务（如AWS Secrets Manager、Azure Key Vault等）

4. **权限控制**
   - 确保.env文件权限设置为600（仅所有者可读写）
   - 在Linux/Mac上：`chmod 600 .env`

## 常见问题

### Q: 如何在不同环境（开发/测试/生产）中使用不同的配置？

A: 可以为每个环境创建不同的.env文件：
- .env.development
- .env.testing
- .env.production

然后在启动时指定加载哪个文件：
```bash
export FLASK_ENV=production
python-dotenv -f .env.production run.py
```

### Q: 如果忘记配置某个环境变量会怎样？

A: 系统会使用配置文件中定义的默认值。对于必须配置的变量（如API密钥），系统会抛出错误提示。

### Q: 如何在Docker中使用环境变量？

A: 在docker-compose.yml中定义环境变量：
```yaml
services:
  web:
    environment:
      - DEEPSEEK_API_KEY=${DEEPSEEK_API_KEY}
      - MYSQL_PASSWORD=${MYSQL_PASSWORD}
```

或者使用env_file：
```yaml
services:
  web:
    env_file:
      - .env
```

## 更新日志

- 2024-03-31: 初始版本，添加所有必要的环境变量配置

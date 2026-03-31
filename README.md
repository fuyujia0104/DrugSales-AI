# 药品销售数据分析平台

一个基于Flask和FastAPI的智能药品销售数据分析系统，提供完整的药品管理、销售数据管理、AI销量预测和智能问答功能。

## 🌟 项目亮点

- **AI驱动**: 集成Qwen大语言模型，实现智能问答和决策支持
- **销量预测**: 基于LSTM深度学习模型，实现精准的药品销量预测
- **RAG知识库**: 构建药品知识图谱，提供准确的药品信息检索
- **微服务架构**: Flask + FastAPI混合架构，兼顾传统Web和AI服务
- **容器化部署**: 完整的Docker支持，一键部署
- **缓存优化**: Redis缓存加速，提升系统性能

## 功能特性

### 🔐 用户管理
- 用户注册和登录系统
- 基于角色的权限控制（管理员/销售员/财务）
- 安全的密码加密存储

### 💊 药品管理
- 药品信息的增删改查
- 库存管理和预警
- 过期药品提醒
- 药品分类管理
- AI自动补全药品保质期和说明书

### 📊 销售数据管理
- 销售记录的添加、编辑、删除
- 实时销售数据录入
- 销售历史查询
- Excel数据导入导出

### 📈 数据分析
- 销售趋势分析
- 药品销售排行
- 月度销售统计
- 利润趋势分析
- 交互式数据可视化图表

### 🤖 AI功能
- **销量预测**: 基于LSTM模型的药品销量预测
- **智能问答**: 基于RAG的药品知识问答
- **进货建议**: AI驱动的智能进货建议
- **趋势分析**: 深度学习驱动的销售趋势分析

## 技术栈

### 后端框架
- **Flask**: 传统Web应用
- **FastAPI**: 高性能AI服务接口
- **SQLAlchemy**: ORM数据库操作

### 数据存储
- **MySQL**: 主数据库
- **Redis**: 缓存和会话管理

### AI/ML框架
- **PyTorch**: 深度学习框架
- **Qwen**: 本地大语言模型
- **Sentence-Transformers**: 文本嵌入
- **FAISS**: 向量检索引擎

### 前端技术
- **Bootstrap 5**: 响应式UI框架
- **Plotly**: 交互式数据可视化
- **Font Awesome**: 图标库

### 部署工具
- **Docker**: 容器化部署
- **Docker Compose**: 多容器编排
- **Nginx**: 反向代理

## 安装和运行

### 方式一：Docker部署（推荐）

#### 1. 环境要求
- Docker 20.10+
- Docker Compose 2.0+

#### 2. 配置环境变量
```bash
cp .env.example .env
# 编辑.env文件，配置数据库密码、模型路径等
```

#### 3. 启动服务
```bash
docker-compose up -d
```

#### 4. 访问应用
- Web应用: http://localhost
- API文档: http://localhost:8000/docs

### 方式二：本地开发

#### 1. 环境要求
- Python 3.9+
- MySQL 8.0+
- Redis 7.0+

#### 2. 安装依赖
```bash
pip install -r requirements.txt
```

#### 3. 配置环境变量
```bash
cp .env.example .env
# 编辑.env文件，配置数据库密码、模型路径等
```

#### 4. 初始化数据库
```bash
python app.py
```
访问 `http://localhost:5000/init_db` 初始化数据库表结构。

#### 5. 构建RAG知识库
```bash
python build_rag_kb.py
```

#### 6. 训练预测模型（可选）
```bash
python train_lstm.py
```

#### 7. 启动服务
```bash
# 方式一：使用启动脚本（同时启动Flask和FastAPI）
python start.py

# 方式二：分别启动
# 终端1：启动Flask
python app.py

# 终端2：启动FastAPI
uvicorn api:app --reload
```

#### 8. 访问应用
- Flask应用: http://localhost:5000
- FastAPI文档: http://localhost:8000/docs

## API文档

### 智能问答接口
```bash
POST /api/chat
Content-Type: application/json

{
  "question": "阿司匹林有什么作用？",
  "context": "可选的上下文信息"
}
```

### 销量预测接口
```bash
POST /api/predict
Content-Type: application/json

{
  "drug_name": "阿司匹林",
  "prediction_days": 30
}
```

### 训练状态接口
```bash
GET /api/train/status
```

## 项目结构

```
药品管理系统-AI/
├── app.py                      # Flask主应用
├── api.py                      # FastAPI AI服务
├── models.py                   # 数据模型定义
├── config.py                   # 配置文件
├── sales_analysis_db.py        # 数据分析模块
├── train_lstm.py              # LSTM模型训练脚本
├── build_rag_kb.py            # RAG知识库构建脚本
├── start.py                   # 服务启动脚本
├── requirements.txt            # Python依赖
├── Dockerfile                 # Docker镜像构建文件
├── docker-compose.yml         # Docker编排文件
├── nginx.conf                 # Nginx配置
├── .env.example              # 环境变量模板
├── .dockerignore             # Docker忽略文件
├── data/                     # 数据目录
│   └── 朝阳医院2024年销售数据.xlsx
├── templates/                # HTML模板
├── static/                  # 静态资源
└── models/                  # 模型目录
    └── *.pt                 # 训练好的模型文件
```

## 系统架构

```
┌─────────────┐
│   Nginx    │
│  (反向代理)  │
└──────┬──────┘
       │
       ├─────────────┬──────────────┐
       │             │              │
┌──────▼──────┐ ┌──▼──────┐ ┌──▼────────┐
│  Flask App  │ │FastAPI  │ │   Redis   │
│  (Web界面)  │ │(AI服务)  │ │  (缓存)   │
└──────┬──────┘ └──┬──────┘ └───────────┘
       │             │
       └──────┬──────┘
              │
       ┌──────▼──────┐
       │   MySQL     │
       │  (数据库)   │
       └─────────────┘
```

## 开发说明

### 添加新的AI功能
1. 在`api.py`中添加新的FastAPI端点
2. 更新相关模型和配置
3. 添加单元测试（可选）

### 训练自定义模型
1. 准备训练数据
2. 修改`train_lstm.py`中的模型参数
3. 运行训练脚本
4. 评估模型性能

### 扩展知识库
1. 在数据库中添加新的药品信息
2. 运行`build_rag_kb.py`更新知识库
3. 测试问答效果

## 贡献指南

欢迎提交Issue和Pull Request！

## 许可证

本项目仅供学习和研究使用。

## 联系方式

如有问题，请提交Issue或联系项目维护者。

## 系统架构

```
大二实训/
├── app.py                 # 主应用文件
├── config.py              # 配置文件
├── models.py              # 数据模型
├── sales_analysis_db.py   # 数据分析模块
├── requirements.txt       # 依赖包列表
├── templates/             # HTML模板
│   ├── base.html         # 基础模板
│   ├── index.html        # 登录页面
│   ├── register.html     # 注册页面
│   ├── drugs.html        # 药品管理页面
│   ├── drug_form.html    # 药品表单
│   ├── drug_table.html   # 药品表格组件
│   ├── inventory_form.html # 库存管理表单
│   ├── sales.html        # 销售数据管理页面
│   ├── sales_form.html   # 销售数据表单
│   └── analysis.html     # 数据分析页面
└── README.md             # 项目说明
```

## 主要功能模块

### 1. 用户认证模块
- 用户注册和登录
- 会话管理
- 权限控制

### 2. 药品管理模块
- 药品信息管理
- 库存管理
- 过期预警

### 3. 销售数据模块
- 销售记录管理
- 数据录入
- 历史查询

### 4. 数据分析模块
- 销售趋势分析
- 数据可视化
- 报表生成

## 数据模型

### SalesData (销售数据)
- 购药时间
- 社保卡号
- 商品信息
- 销售数量和金额

### Drug (药品信息)
- 药品基本信息
- 库存信息
- 有效期管理

### Worker (用户)
- 用户认证信息
- 角色权限

## 使用说明

1. **首次使用**: 注册新用户账号
2. **药品管理**: 添加和管理药品信息
3. **销售录入**: 通过界面添加销售记录
4. **数据分析**: 查看销售分析报告和图表

## 开发说明

- 系统采用MVC架构
- 使用SQLAlchemy ORM进行数据库操作
- 前端使用Bootstrap响应式设计
- 数据可视化使用Plotly动态图表

## 注意事项

- 确保MySQL服务正常运行
- 定期备份数据库数据
- 及时更新依赖包版本
- 生产环境请修改默认配置

## 许可证

本项目仅供学习和研究使用。

## 账号与密码说明

系统内置三种角色用户，初始账号和密码如下：

- 管理员：admin / admin123
- 销售员：sales / 111111
- 财务：finance / 111111

请首次登录后及时修改密码以保证账户安全。 
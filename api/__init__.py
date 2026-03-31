"""FastAPI应用"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import predict_router, chat_router

# 创建FastAPI应用
app = FastAPI(
    title="药品管理系统AI服务",
    description="提供药品销量预测、智能问答等AI功能",
    version="1.0.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(predict_router)
app.include_router(chat_router)

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "药品管理系统AI服务",
        "version": "1.0.0",
        "endpoints": {
            "predict": "/api/predict - 药品销量预测",
            "chat": "/api/chat - 智能问答"
        }
    }

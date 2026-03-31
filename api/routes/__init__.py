"""API路由"""
from api.routes.predict import predict_router
from api.routes.chat import chat_router

__all__ = ['predict_router', 'chat_router']

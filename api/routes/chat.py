
"""智能问答API路由"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import sentence_transformers
import faiss
import json
import os
import logging
from ai.models.qwen import get_qwen_model
from config.settings import CACHE_DIR
import pickle

logger = logging.getLogger(__name__)

# 创建路由器
chat_router = APIRouter(prefix="/api/chat", tags=["智能问答"])

# 请求和响应模型
class ChatRequest(BaseModel):
    question: str
    context: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    sources: Optional[List[str]] = None

# 全局变量
sentence_model = None
faiss_index = None
knowledge_base = None

def load_models():
    """加载模型和知识库"""
    global sentence_model, faiss_index, knowledge_base

    try:
        # 加载句子嵌入模型
        logger.info("加载句子嵌入模型...")
        sentence_model = sentence_transformers.SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

        # 加载FAISS索引和知识库
        logger.info("加载知识库...")
        index_path = os.path.join(CACHE_DIR, 'faiss_index.bin')
        kb_path = os.path.join(CACHE_DIR, 'knowledge_base.json')

        if index_path.exists() and kb_path.exists():
            faiss_index = faiss.read_index(str(index_path))
            with open(kb_path, 'r', encoding='utf-8') as f:
                knowledge_base = json.load(f)
            logger.info("知识库加载成功")
        else:
            logger.warning("知识库文件不存在，请先运行构建知识库脚本")
            return False

        return True
    except Exception as e:
        logger.error(f"加载模型失败: {str(e)}")
        return False

# 在模块加载时初始化模型
load_models()

@chat_router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    智能问答接口

    参数:
        question: 用户问题
        context: 可选的上下文信息

    返回:
        answer: AI回答
        sources: 相关来源列表
    """
    try:
        if sentence_model is None or faiss_index is None or knowledge_base is None:
            raise HTTPException(status_code=500, detail="模型或知识库未加载，请先运行构建知识库脚本")

        # 使用RAG检索相关文档
        question_embedding = sentence_model.encode([request.question])
        D, I = faiss_index.search(question_embedding, k=3)  # 检索最相关的3个文档

        # 构建提示词
        context_docs = [knowledge_base[i] for i in I[0]]
        context_text = "\n".join([
            f"- {doc['name']}: {doc['description']}"
            for doc in context_docs
        ])

        prompt = f"""你是一个专业的药品管理系统助手。请根据以下药品信息回答用户问题。

药品信息:
{context_text}

用户问题: {request.question}

请提供专业、准确的回答。如果信息不足，请诚实地说明。"""

        # 使用Qwen模型生成回答
        qwen_model = get_qwen_model()
        answer = qwen_model.generate(prompt)

        # 构建响应
        response = {
            "answer": answer,
            "sources": [doc['name'] for doc in context_docs]
        }

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"问答失败: {str(e)}")

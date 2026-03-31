"""
RAG向量检索器
"""
import json
import pickle
import logging
from pathlib import Path
from sentence_transformers import SentenceTransformer
import faiss
from config.settings import EMBEDDING_MODEL, CACHE_DIR

logger = logging.getLogger(__name__)


class VectorRetriever:
    """
    向量检索器
    """
    def __init__(self, embedding_model_name=EMBEDDING_MODEL):
        """
        初始化检索器

        参数:
            embedding_model_name: 嵌入模型名称
        """
        self.embedding_model = SentenceTransformer(embedding_model_name)
        self.faiss_index = None
        self.knowledge_base = []
        self._load_from_cache()

    def _load_from_cache(self):
        """
        从缓存加载索引和知识库
        """
        try:
            cache_dir = Path(CACHE_DIR)

            # 加载FAISS索引
            index_path = cache_dir / 'faiss_index.bin'
            if index_path.exists():
                self.faiss_index = faiss.read_index(str(index_path))
                logger.info(f"成功加载FAISS索引，包含 {self.faiss_index.ntotal} 个向量")
            else:
                logger.warning("FAISS索引文件不存在，请先运行知识库构建脚本")

            # 加载知识库
            kb_path = cache_dir / 'knowledge_base.json'
            if kb_path.exists():
                with open(kb_path, 'r', encoding='utf-8') as f:
                    self.knowledge_base = json.load(f)
                logger.info(f"成功加载知识库，包含 {len(self.knowledge_base)} 条记录")
            else:
                logger.warning("知识库文件不存在，请先运行知识库构建脚本")

        except Exception as e:
            logger.error(f"从缓存加载失败: {str(e)}")

    def search(self, query, top_k=3):
        """
        检索相关文档

        参数:
            query: 查询文本
            top_k: 返回的文档数量

        返回:
            相关文档列表
        """
        if self.faiss_index is None or not self.knowledge_base:
            logger.warning("检索器未初始化，请先构建知识库")
            return []

        try:
            # 生成查询嵌入
            query_embedding = self.embedding_model.encode([query])

            # 搜索最相关的文档
            D, I = self.faiss_index.search(query_embedding, k=top_k)

            # 返回相关文档
            results = [self.knowledge_base[i] for i in I[0]]
            return results

        except Exception as e:
            logger.error(f"检索失败: {str(e)}")
            return []


# 全局检索器实例
retriever = None


def get_retriever():
    """
    获取检索器实例（单例模式）
    """
    global retriever
    if retriever is None:
        retriever = VectorRetriever()
    return retriever

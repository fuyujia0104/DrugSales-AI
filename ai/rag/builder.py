"""
RAG知识库构建
"""
import os
import json
import pickle
import logging
from datetime import datetime
from sentence_transformers import SentenceTransformer
import faiss
from config.settings import EMBEDDING_MODEL, CACHE_DIR
from config.database import SessionLocal
from models import Drug

logger = logging.getLogger(__name__)


class KnowledgeBaseBuilder:
    """
    知识库构建器
    """
    def __init__(self, embedding_model_name=EMBEDDING_MODEL):
        """
        初始化知识库构建器

        参数:
            embedding_model_name: 嵌入模型名称
        """
        self.embedding_model = SentenceTransformer(embedding_model_name)
        self.knowledge_base = []
        self.faiss_index = None

    def load_drug_data(self):
        """
        从数据库加载药品数据
        """
        logger.info("正在从数据库加载药品数据...")
        session = SessionLocal()
        try:
            drugs = session.query(Drug).all()

            for drug in drugs:
                # 构建药品描述
                description = drug.description or f"{drug.name}是一种药品"
                if drug.category:
                    description += f"，属于{drug.category}类别"
                if drug.manufacturer:
                    description += f"，由{drug.manufacturer}生产"
                if drug.specification:
                    description += f"，规格为{drug.specification}"

                # 添加到知识库
                self.knowledge_base.append({
                    'id': drug.id,
                    'name': drug.name,
                    'category': drug.category,
                    'description': description,
                    'manufacturer': drug.manufacturer,
                    'specification': drug.specification,
                    'stock': drug.stock,
                    'min_stock': drug.min_stock,
                    'purchase_price': float(drug.purchase_price) if drug.purchase_price else None
                })

            logger.info(f"成功加载 {len(self.knowledge_base)} 条药品信息")

        finally:
            session.close()

    def build_embeddings(self):
        """
        为知识库构建向量嵌入
        """
        logger.info("正在生成嵌入向量...")

        # 准备文本数据
        texts = [
            f"{item['name']} {item['category']} {item['description']}"
            for item in self.knowledge_base
        ]

        # 生成嵌入
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)

        logger.info(f"嵌入向量生成完成，维度: {embeddings.shape}")
        return embeddings

    def build_faiss_index(self, embeddings):
        """
        构建FAISS索引

        参数:
            embeddings: 嵌入向量
        """
        logger.info("正在构建FAISS索引...")

        dimension = embeddings.shape[1]
        self.faiss_index = faiss.IndexFlatL2(dimension)
        self.faiss_index.add(embeddings)

        logger.info(f"FAISS索引构建完成，包含 {self.faiss_index.ntotal} 个向量")

    def save_to_cache(self):
        """
        保存到本地缓存
        """
        logger.info("正在保存知识库到本地缓存...")

        # 创建缓存目录
        CACHE_DIR.mkdir(exist_ok=True)

        # 保存FAISS索引
        index_path = CACHE_DIR / 'faiss_index.bin'
        faiss.write_index(self.faiss_index, str(index_path))

        # 保存知识库
        kb_path = CACHE_DIR / 'knowledge_base.json'
        with open(kb_path, 'w', encoding='utf-8') as f:
            json.dump(self.knowledge_base, f, ensure_ascii=False, indent=2)

        # 保存元数据
        metadata = {
            'total_items': len(self.knowledge_base),
            'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'model': EMBEDDING_MODEL
        }
        metadata_path = CACHE_DIR / 'kb_metadata.json'
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)

        logger.info("知识库已成功保存到本地缓存")

    def build(self):
        """
        构建完整的知识库
        """
        logger.info("=" * 50)
        logger.info("开始构建RAG知识库")
        logger.info("=" * 50)

        try:
            # 1. 加载药品数据
            self.load_drug_data()

            if not self.knowledge_base:
                logger.error("没有找到药品数据，无法构建知识库")
                return False

            # 2. 构建嵌入向量
            embeddings = self.build_embeddings()

            # 3. 构建FAISS索引
            self.build_faiss_index(embeddings)

            # 4. 保存到缓存
            self.save_to_cache()

            logger.info("=" * 50)
            logger.info("RAG知识库构建完成！")
            logger.info("=" * 50)

            return True

        except Exception as e:
            logger.error(f"构建知识库失败: {str(e)}")
            return False


def build_knowledge_base():
    """
    构建知识库的便捷函数
    """
    builder = KnowledgeBaseBuilder()
    return builder.build()

"""
RAG答案生成器
"""
import logging
from ai.models.qwen import get_qwen_model
from ai.rag.retriever import get_retriever

logger = logging.getLogger(__name__)


class AnswerGenerator:
    """
    答案生成器
    """
    def __init__(self):
        """
        初始化生成器
        """
        self.qwen_model = get_qwen_model()
        self.retriever = get_retriever()

    def generate_answer(self, question, context=None, top_k=3):
        """
        生成回答

        参数:
            question: 用户问题
            context: 可选的上下文
            top_k: 检索的文档数量

        返回:
            回答和来源
        """
        try:
            # 使用RAG检索相关文档
            context_docs = self.retriever.search(question, top_k=top_k)

            # 构建上下文文本
            context_text = "\n".join([
                f"- {doc['name']}: {doc['description']}"
                for doc in context_docs
            ])

            # 构建提示词
            if context:
                prompt = f"""你是一个专业的药品管理系统助手。

上下文信息:
{context}

药品信息:
{context_text}

用户问题: {question}

请根据以上信息提供专业、准确的回答。如果信息不足，请诚实地说明。"""
            else:
                prompt = f"""你是一个专业的药品管理系统助手。

药品信息:
{context_text}

用户问题: {question}

请根据以上信息提供专业、准确的回答。如果信息不足，请诚实地说明。"""

            # 使用Qwen模型生成回答
            answer = self.qwen_model.generate(
                prompt,
                max_length=512,
                temperature=0.7,
                top_p=0.9
            )

            return {
                'answer': answer,
                'sources': [doc['name'] for doc in context_docs]
            }

        except Exception as e:
            logger.error(f"生成回答失败: {str(e)}")
            raise


# 全局生成器实例
generator = None


def get_generator():
    """
    获取生成器实例（单例模式）
    """
    global generator
    if generator is None:
        generator = AnswerGenerator()
    return generator

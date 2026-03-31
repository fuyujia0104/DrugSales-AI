"""
Qwen大语言模型加载和管理
"""
import torch
from modelscope import AutoModelForCausalLM, AutoTokenizer
from config.settings import QWEN_MODEL_PATH, QWEN_DEVICE
import logging

logger = logging.getLogger(__name__)


class QwenModel:
    """
    Qwen模型管理类
    """
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self._load_model()

    def _load_model(self):
        """
        加载Qwen模型
        """
        try:
            logger.info(f"正在加载Qwen模型: {QWEN_MODEL_PATH}")
            self.tokenizer = AutoTokenizer.from_pretrained(
                QWEN_MODEL_PATH,
                trust_remote_code=True
            )

            self.model = AutoModelForCausalLM.from_pretrained(
                QWEN_MODEL_PATH,
                device_map="auto" if QWEN_DEVICE == "cuda" else "cpu",
                trust_remote_code=True
            )
            self.model.eval()
            logger.info("Qwen模型加载成功")
        except Exception as e:
            logger.error(f"Qwen模型加载失败: {str(e)}")
            raise

    def generate(self, prompt, max_length=512, temperature=0.7, top_p=0.9):
        """
        生成回答

        参数:
            prompt: 提示词
            max_length: 最大生成长度
            temperature: 温度参数
            top_p: top-p采样参数

        返回:
            生成的文本
        """
        try:
            inputs = self.tokenizer(prompt, return_tensors="pt")
            outputs = self.model.generate(
                **inputs,
                max_length=max_length,
                temperature=temperature,
                top_p=top_p,
                do_sample=True
            )
            answer = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            return answer
        except Exception as e:
            logger.error(f"生成回答失败: {str(e)}")
            raise


# 全局模型实例
qwen_model = None


def get_qwen_model():
    """
    获取Qwen模型实例（单例模式）
    """
    global qwen_model
    if qwen_model is None:
        qwen_model = QwenModel()
    return qwen_model

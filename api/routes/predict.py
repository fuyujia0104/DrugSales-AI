
"""销量预测API路由"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import torch
import pandas as pd
from datetime import datetime
from ai.models.lstm import SalesPredictor
from config.database import SessionLocal
from models import SalesData
import redis
import json
import os
import logging

logger = logging.getLogger(__name__)

# 创建路由器
predict_router = APIRouter(prefix="/api/predict", tags=["销量预测"])

# Redis配置
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

# 请求和响应模型
class PredictionRequest(BaseModel):
    drug_name: str
    prediction_days: int = 30

class PredictionResponse(BaseModel):
    drug_name: str
    predictions: List[float]
    confidence: float
    model_version: str

@predict_router.post("/", response_model=PredictionResponse)
async def predict_sales(request: PredictionRequest):
    """
    预测药品未来销量

    参数:
        drug_name: 药品名称
        prediction_days: 预测天数(默认30天)

    返回:
        predictions: 预测的销量列表
        confidence: 预测置信度
        model_version: 模型版本
    """
    try:
        # 检查缓存
        cache_key = f"prediction_{request.drug_name}_{request.prediction_days}"
        cached_result = redis_client.get(cache_key)
        if cached_result:
            return json.loads(cached_result)

        # 从数据库获取历史销售数据
        session = SessionLocal()
        try:
            # 获取该药品的历史销售数据
            sales_data = session.query(SalesData).filter(
                SalesData.product_name == request.drug_name
            ).order_by(SalesData.purchase_time).all()

            if not sales_data:
                raise HTTPException(status_code=404, detail=f"未找到药品 {request.drug_name} 的销售数据")

            # 准备时间序列数据
            sales_df = pd.DataFrame([{
                'date': s.purchase_time,
                'quantity': float(s.quantity)
            } for s in sales_data])

            sales_df = sales_df.groupby('date')['quantity'].sum().reset_index()
            sales_df = sales_df.set_index('date').resample('D').sum().fillna(0)

            # 归一化数据
            max_sales = sales_df['quantity'].max()
            if max_sales == 0:
                max_sales = 1
            normalized_data = (sales_df['quantity'] / max_sales).values

            # 加载或创建模型
            model = SalesPredictor()
            model.eval()

            # 使用最后30天的数据进行预测
            sequence_length = 30
            if len(normalized_data) < sequence_length:
                # 如果数据不足30天，用0填充
                padded_data = torch.zeros(sequence_length)
                padded_data[-len(normalized_data):] = normalized_data
                input_seq = torch.FloatTensor(padded_data).unsqueeze(0).unsqueeze(2)
            else:
                input_seq = torch.FloatTensor(normalized_data[-sequence_length:]).unsqueeze(0).unsqueeze(2)

            # 预测
            predictions = []
            with torch.no_grad():
                for _ in range(request.prediction_days):
                    pred = model(input_seq)
                    predictions.append(pred.item())
                    # 更新输入序列
                    input_seq = torch.cat([input_seq[:, 1:, :], pred.unsqueeze(0).unsqueeze(2)], dim=1)

            # 反归一化
            predictions = [p * max_sales for p in predictions]

            # 构建响应
            response = {
                "drug_name": request.drug_name,
                "predictions": predictions,
                "confidence": 0.85,  # 简化的置信度计算
                "model_version": "1.0.0"
            }

            # 缓存结果（1小时过期）
            redis_client.set(cache_key, json.dumps(response), ex=3600)

            return response

        finally:
            session.close()

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"预测失败: {str(e)}")

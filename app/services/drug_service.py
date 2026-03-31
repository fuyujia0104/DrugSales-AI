
"""药品业务逻辑服务"""
import requests
import re
import logging
from flask import current_app

logger = logging.getLogger(__name__)

def get_drug_shelf_life(drug_name):
    """
    用AI获取药品保质期（月），AI只返回数字。

    参数:
        drug_name: 药品名称

    返回:
        保质期（月）
    """
    api_key = current_app.config.get('DEEPSEEK_API_KEY')
    api_url = current_app.config.get('DEEPSEEK_API_URL')
    model = current_app.config.get('DEEPSEEK_MODEL')
    
    if not api_key:
        raise ValueError("未配置DEEPSEEK_API_KEY环境变量")
    
    prompt = f"请只回答药品【{drug_name}】的保质期（月），只返回数字，不要其他内容。"
    print(f"[AI请求] 药品: {drug_name}")

    try:
        response = requests.post(
            api_url,
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}]
            },
            timeout=30
        )
        print(f"[AI返回] {drug_name}: {response.text}")
        content = response.json()["choices"][0]["message"]["content"]
        print(f"[AI内容repr] {repr(content)}")
        # 只提取全部为数字的部分
        nums = re.findall(r"[0-9]{1,3}", content)
        if not nums:
            raise ValueError("未能从AI返回中提取到保质期，请人工补录")
        shelf_life = int(nums[0])
        return shelf_life
    except Exception as e:
        logger.error(f"[AI异常] {drug_name}: {e}")
        raise

def get_drug_shelf_life_and_desc(drug_name):
    """
    调用AI获取药品保质期（月）和说明书（此处说明书返回空字符串）。

    参数:
        drug_name: 药品名称

    返回:
        (保质期, 说明书) 元组
    """
    shelf_life = get_drug_shelf_life(drug_name)
    desc = ""  # 如需AI补全说明书可后续扩展
    return shelf_life, desc

def get_ai_purchase_suggestion():
    """
    获取AI进货建议

    返回:
        AI建议文本
    """
    from models import SalesData, Drug
    from datetime import date, timedelta
    import collections

    today = date.today()
    three_months_ago = today - timedelta(days=90)
    sales = SalesData.query.filter(SalesData.purchase_time >= three_months_ago).all()
    drug_map = {d.name: d.category or '未知类别' for d in Drug.query.all()}
    category_counter = collections.defaultdict(int)

    for s in sales:
        category = drug_map.get(s.product_name, '未知类别')
        try:
            category_counter[category] += int(float(s.quantity))
        except Exception:
            category_counter[category] += 0

    prompt = "请根据以下药品类别的近三个月销售数据，分析并给出下一季度进货应重点关注的药品类别，并说明理由：\n"
    for cat, qty in sorted(category_counter.items(), key=lambda x: -x[1]):
        prompt += f"类别：{cat}，销售数量：{qty}\n"
    prompt += "请用中文，条理清晰，适合管理者决策。"

    api_key = current_app.config.get('DEEPSEEK_API_KEY')
    api_url = current_app.config.get('DEEPSEEK_API_URL')
    model = current_app.config.get('DEEPSEEK_MODEL')
    
    if not api_key:
        raise ValueError("未配置DEEPSEEK_API_KEY环境变量")
    
    try:
        response = requests.post(
            api_url,
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}]
            },
            timeout=30
        )
        print("AI接口原始返回：", response.text)  # 关键调试
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        return content
    except Exception as e:
        logger.error("AI接口异常：", e)
        print("AI接口原始返回：", getattr(response, 'text', '无返回'))
        return f"AI建议获取失败: {e}"

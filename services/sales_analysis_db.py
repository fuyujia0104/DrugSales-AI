import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime, timedelta
from models import db, SalesData, Drug
from decimal import Decimal
import plotly.graph_objs as go
import plotly.io as pio
import pymysql
from config.settings import MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False


def load_data_from_db():
    """从数据库加载药品销售数据"""
    try:
        # 从数据库查询所有销售记录
        records = SalesData.query.all()
        
        if not records:
            print("数据库中暂无销售数据！")
            return pd.DataFrame()
        
        # 转换为DataFrame
        data = []
        for record in records:
            data.append({
                'purchase_time': record.purchase_time,
                'social_security': record.social_security,
                'product_code': record.product_code,
                'product_name': record.product_name,
                'quantity': float(record.quantity),
                'amount_receivable': float(record.amount_receivable),
                'amount_received': float(record.amount_received)
            })
        
        df = pd.DataFrame(data)
        print(f"从数据库加载了 {len(df)} 条销售记录！")
        return df
        
    except Exception as e:
        print(f"从数据库加载数据失败: {e}")
        return pd.DataFrame()


def load_data_from_excel():
    """从Excel文件加载数据（备用方案）"""
    filename = './data/朝阳医院2024年销售数据.xlsx'
    try:
        data = pd.read_excel(filename, sheet_name='Sheet1', dtype='object')
        print("从Excel文件加载数据成功！")
        return data
    except Exception as e:
        print(f"从Excel文件加载数据失败: {e}")
        return pd.DataFrame()


def clean_data(data):
    """数据清洗"""
    if data.empty:
        return data
    
    # 重命名列
    if '购药时间' in data.columns:
        data.rename(columns={'购药时间': 'purchase_time'}, inplace=True)

    # 处理缺失值
    data = data.dropna(subset=['purchase_time', 'social_security', 'product_name'], how='any')

    # 处理日期时间
    if data['purchase_time'].dtype == 'object':
        # 去除日期中的星期信息
        def splittime(timecolumn):
            timelist = []
            for val in timecolumn:
                if pd.isna(val):
                    timelist.append(None)
                elif isinstance(val, str):
                    date = val.split(' ')[0]
                    timelist.append(date)
                else:
                    timelist.append(val)
            return pd.Series(timelist)

        time = data.loc[:, 'purchase_time']
        timedata = splittime(time)
        data['purchase_time'] = pd.to_datetime(timedata, format='%Y-%m-%d', errors='coerce').dt.date

    # 再次处理缺失值
    data = data.dropna(subset=['purchase_time'], how='any')

    # 处理异常值
    data = data[data['quantity'] > 0]

    # 删除重复数据
    data = data.drop_duplicates(subset=['purchase_time', 'social_security'])

    # 数据排序
    data = data.sort_values(by='purchase_time', ascending=True)
    data = data.reset_index(drop=True)

    # 转换数据类型
    for col in ['quantity', 'amount_receivable', 'amount_received']:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors='coerce')
            data[col] = data[col].fillna(0)

    print("数据清洗完成！")
    print("Cleaned columns:", data.columns)
    return data


def analyze_data(data):
    """数据分析"""
    if data.empty:
        return {
            '总消费次数': 0,
            '总月份数': 0,
            '月均消费次数': 0,
            '月均消费金额': 0,
            '客单价': 0,
            'conclusion': ["暂无数据"]
        }
    # 月均消费次数
    num = data.shape[0]
    start = pd.to_datetime(data['purchase_time']).min()
    end = pd.to_datetime(data['purchase_time']).max()
    totaldays = (end - start).days
    months = totaldays // 30 if totaldays > 0 else 1
    count_month_mean = num // months if months > 0 else num
    # 月均消费金额
    money = data['amount_received'].sum()
    money_month_mean = money // months if months > 0 else money
    # 客单价
    p = money / num if num > 0 else 0
    # 动态结论
    conclusion = []
    # 1. 消费金额最少的月份
    data['month'] = pd.to_datetime(data['purchase_time']).dt.month
    monthly = data.groupby('month')['amount_received'].sum()
    if not monthly.empty:
        min_month = int(monthly.idxmin())
        conclusion.append(f"{min_month}月消费金额最少（数据可能不完整）")
    # 2. 消费金额下降的月份（环比下降）
    monthly_diff = monthly.diff()
    for m, diff in monthly_diff.items():
        if diff < 0:
            conclusion.append(f"{m}月消费金额下降")
    # 3. 销量最高药品
    top_medicine = data.groupby('product_name')['quantity'].sum().sort_values(ascending=False)
    if not top_medicine.empty:
        top_name = top_medicine.index[0]
        conclusion.append(f"{top_name}销量最高")
    # 4. 心脑血管药品占比（示例：名称含"心"或"脑"）
    heart_brain = top_medicine[top_medicine.index.str.contains('心|脑')]
    if not heart_brain.empty:
        conclusion.append("心脑血管药品占据销售前列")
    # 5. 客单价
    conclusion.append(f"客单价约{round(p,2)}元，消费稳定")
    print("\n业务指标分析结果:")
    print(f"总消费次数: {num} 次")
    print(f"总月份数: {months} 个月")
    print(f"月均消费次数: {count_month_mean} 次")
    print(f"月均消费金额: {money_month_mean:.2f} 元")
    print(f"客单价: {p:.2f} 元")
    return {
        '总消费次数': num,
        '总月份数': months,
        '月均消费次数': count_month_mean,
        '月均消费金额': round(money_month_mean, 2),
        '客单价': round(p, 2),
        'conclusion': conclusion
    }


def visualize_data(data, analysis_results):
    """动态可视化（Plotly）"""
    visualizations = {}
    if data.empty:
        print("没有数据可以可视化！")
        visualizations['daily_sales'] = '<div>暂无数据</div>'
        visualizations['monthly_sales'] = '<div>暂无数据</div>'
        visualizations['top_medicines'] = '<div>暂无数据</div>'
        visualizations['stock_vs_sales'] = '<div>暂无数据</div>'
        return visualizations

    # 按天消费金额趋势
    daily = data.groupby('purchase_time')['amount_received'].sum().reset_index()
    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(
        x=daily['purchase_time'],
        y=daily['amount_received'],
        mode='lines+markers',
        name='消费金额'
    ))
    fig1.update_layout(title='按天消费金额趋势', xaxis_title='日期', yaxis_title='实收金额',
        margin=dict(l=20, r=20, t=40, b=20), autosize=True, width=None, height=400)
    visualizations['daily_sales'] = pio.to_html(fig1, full_html=False, include_plotlyjs=True)

    # 按月消费金额分布
    data['month'] = pd.to_datetime(data['purchase_time']).dt.month
    monthly = data.groupby('month')['amount_received'].sum().reset_index()
    fig2 = go.Figure()
    fig2.add_trace(go.Bar(
        x=monthly['month'],
        y=monthly['amount_received'],
        name='月销售金额'
    ))
    fig2.update_layout(title='按月消费金额分布', xaxis_title='月份', yaxis_title='实收金额',
        margin=dict(l=20, r=20, t=40, b=20), autosize=True, width=None, height=400)
    visualizations['monthly_sales'] = pio.to_html(fig2, full_html=False, include_plotlyjs=True)

    # 药品销售前十名
    top = data.groupby('product_name')['quantity'].sum().sort_values(ascending=False).head(10).reset_index()
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(
        x=top['product_name'],
        y=top['quantity'],
        name='销售数量'
    ))
    fig3.update_layout(title='药品销售前十名', xaxis_title='药品名称', yaxis_title='销售数量',
        margin=dict(l=20, r=20, t=40, b=20), autosize=True, width=None, height=400)
    visualizations['top_medicines'] = pio.to_html(fig3, full_html=False, include_plotlyjs=True)

    # 库存-销售散点图
    try:
        # 统计每种药品的年销售总量
        sales_sum = data.groupby('product_name')['quantity'].sum().reset_index()
        # 查询所有药品库存
        drug_stocks = {d.name: d.stock for d in Drug.query.all()}
        # 合并数据
        sales_sum['stock'] = sales_sum['product_name'].map(drug_stocks)
        # 只保留有库存数据的药品
        plot_df = sales_sum.dropna(subset=['stock'])
        fig4 = go.Figure()
        fig4.add_trace(go.Scatter(
            x=plot_df['stock'],
            y=plot_df['quantity'],
            mode='markers+text',
            text=plot_df['product_name'],
            textposition='top center',
            marker=dict(size=12, color='rgba(255, 99, 71, 0.7)', line=dict(width=1, color='DarkSlateGrey')),
            name='药品'
        ))
        fig4.update_layout(title='库存-销售散点图', xaxis_title='当前库存', yaxis_title='年销售总量',
            margin=dict(l=20, r=20, t=40, b=20), autosize=True, width=None, height=400)
        visualizations['stock_vs_sales'] = pio.to_html(fig4, full_html=False, include_plotlyjs=True)
    except Exception as e:
        print(f"生成库存-销售散点图失败: {e}")
        visualizations['stock_vs_sales'] = f'<div>生成库存-销售散点图失败: {e}</div>'

    # 毛利率分布图
    try:
        # 获取所有药品的进货单价
        drug_price_map = {d.name: float(d.purchase_price) if d.purchase_price is not None else 0 for d in Drug.query.all()}
        # 统计每种药品的销售均价
        sales_price = data.groupby('product_name').apply(lambda x: x['amount_received'].sum() / x['quantity'].sum() if x['quantity'].sum() > 0 else 0)
        sales_price = sales_price.reset_index().rename(columns={0: 'sale_price'})
        sales_price['purchase_price'] = sales_price['product_name'].map(drug_price_map)
        # 计算毛利率
        sales_price['profit_margin'] = (sales_price['sale_price'] - sales_price['purchase_price']) / sales_price['sale_price'] * 100
        # 只保留有销售且有进货价的药品
        plot_df = sales_price.dropna(subset=['profit_margin'])
        fig5 = go.Figure()
        fig5.add_trace(go.Bar(
            x=plot_df['product_name'],
            y=plot_df['profit_margin'],
            name='毛利率(%)',
            marker_color='rgba(0, 204, 150, 0.7)'
        ))
        fig5.update_layout(title='各药品毛利率分布', xaxis_title='药品名称', yaxis_title='毛利率(%)',
            margin=dict(l=20, r=20, t=40, b=20), autosize=True, width=None, height=400)
        visualizations['profit_margin'] = pio.to_html(fig5, full_html=False, include_plotlyjs=True)
    except Exception as e:
        print(f"生成毛利率分布图失败: {e}")
        visualizations['profit_margin'] = f'<div>生成毛利率分布图失败: {e}</div>'

    # 利润趋势图
    try:
        # 统计每月销售额和进货成本
        data['month'] = pd.to_datetime(data['purchase_time']).dt.to_period('M')
        # 销售额
        monthly_sales = data.groupby('month')['amount_received'].sum()
        # 进货成本
        data['purchase_price'] = data['product_name'].map(drug_price_map)
        data['cost'] = data['quantity'] * data['purchase_price']
        monthly_cost = data.groupby('month')['cost'].sum()
        # 利润
        monthly_profit = monthly_sales - monthly_cost
        fig6 = go.Figure()
        fig6.add_trace(go.Scatter(
            x=monthly_profit.index.astype(str),
            y=monthly_profit.values,
            mode='lines+markers',
            name='利润',
            line=dict(color='orange')
        ))
        fig6.update_layout(title='月度利润趋势', xaxis_title='月份', yaxis_title='利润(元)',
            margin=dict(l=20, r=20, t=40, b=20), autosize=True, width=None, height=400)
        visualizations['profit_trend'] = pio.to_html(fig6, full_html=False, include_plotlyjs=True)
    except Exception as e:
        print(f"生成利润趋势图失败: {e}")
        visualizations['profit_trend'] = f'<div>生成利润趋势图失败: {e}</div>'

    # 药品销售金额占比饼图
    try:
        pie_data = data.groupby('product_name')['amount_received'].sum().reset_index()
        fig_pie = go.Figure(data=[go.Pie(labels=pie_data['product_name'], values=pie_data['amount_received'], hole=0.3)])
        fig_pie.update_layout(title='药品销售金额占比', margin=dict(l=20, r=20, t=40, b=20), autosize=True, width=None, height=600)
        visualizations['sales_pie'] = pio.to_html(fig_pie, full_html=False, include_plotlyjs=True)
    except Exception as e:
        print(f"生成药品销售金额占比饼图失败: {e}")
        visualizations['sales_pie'] = f'<div>生成药品销售金额占比饼图失败: {e}</div>'

    # 月度销售金额折线图
    try:
        data['month_line'] = pd.to_datetime(data['purchase_time']).dt.to_period('M')
        monthly_line = data.groupby('month_line')['amount_received'].sum().reset_index()
        fig_line = go.Figure()
        fig_line.add_trace(go.Scatter(
            x=monthly_line['month_line'].astype(str),
            y=monthly_line['amount_received'],
            mode='lines+markers',
            name='月销售金额'
        ))
        fig_line.update_layout(title='月度销售金额趋势', xaxis_title='月份', yaxis_title='实收金额', margin=dict(l=20, r=20, t=40, b=20), autosize=True, width=None, height=600)
        visualizations['monthly_sales_line'] = pio.to_html(fig_line, full_html=False, include_plotlyjs=True)
    except Exception as e:
        print(f"生成月度销售金额折线图失败: {e}")
        visualizations['monthly_sales_line'] = f'<div>生成月度销售金额折线图失败: {e}</div>'

    # 畅销药品排行（前10）
    try:
        best_sellers = data.groupby('product_name')['quantity'].sum().sort_values(ascending=False).head(10).reset_index()
        fig_best = go.Figure()
        fig_best.add_trace(go.Bar(
            x=best_sellers['product_name'],
            y=best_sellers['quantity'],
            name='畅销药品'
        ))
        fig_best.update_layout(title='畅销药品排行（前10）', xaxis_title='药品名称', yaxis_title='销售数量', margin=dict(l=20, r=20, t=40, b=20), autosize=True, width=None, height=400)
        visualizations['best_sellers'] = pio.to_html(fig_best, full_html=False, include_plotlyjs=True)
        # 表格html
        visualizations['best_sellers_table'] = best_sellers.to_html(index=False, classes='table table-striped table-sm', border=0)
    except Exception as e:
        print(f"生成畅销药品排行失败: {e}")
        visualizations['best_sellers'] = f'<div>生成畅销药品排行失败: {e}</div>'
        visualizations['best_sellers_table'] = ''

    # 滞销药品排行（后10）
    try:
        worst_sellers = data.groupby('product_name')['quantity'].sum().sort_values(ascending=True).head(10).reset_index()
        fig_worst = go.Figure()
        fig_worst.add_trace(go.Bar(
            x=worst_sellers['product_name'],
            y=worst_sellers['quantity'],
            name='滞销药品', marker_color='gray'
        ))
        fig_worst.update_layout(title='滞销药品排行（后10）', xaxis_title='药品名称', yaxis_title='销售数量', margin=dict(l=20, r=20, t=40, b=20), autosize=True, width=None, height=400)
        visualizations['worst_sellers'] = pio.to_html(fig_worst, full_html=False, include_plotlyjs=True)
        # 表格html
        visualizations['worst_sellers_table'] = worst_sellers.to_html(index=False, classes='table table-striped table-sm', border=0)
    except Exception as e:
        print(f"生成滞销药品排行失败: {e}")
        visualizations['worst_sellers'] = f'<div>生成滞销药品排行失败: {e}</div>'
        visualizations['worst_sellers_table'] = ''

    # 销售预测（基于月度销售数量线性回归）
    try:
        import numpy as np
        monthly = data.copy()
        monthly['month'] = pd.to_datetime(monthly['purchase_time']).dt.to_period('M')
        monthly_group = monthly.groupby('month')['quantity'].sum().reset_index()
        # 构造自变量x（0,1,2,...）和因变量y
        x = np.arange(len(monthly_group))
        y = monthly_group['quantity'].values
        # 线性拟合
        if len(x) > 1:
            coef = np.polyfit(x, y, 1)
            predict_x = np.arange(len(x)+3)
            predict_y = np.polyval(coef, predict_x)
            # 预测月份标签
            last_month = pd.Period(monthly_group['month'].iloc[-1], freq='M')
            future_months = [str((last_month + i).strftime('%Y-%m')) for i in range(1,4)]
            all_months = list(monthly_group['month'].astype(str)) + future_months
            fig_forecast = go.Figure()
            fig_forecast.add_trace(go.Scatter(x=monthly_group['month'].astype(str), y=y, mode='lines+markers', name='历史销售数量'))
            fig_forecast.add_trace(go.Scatter(x=all_months, y=predict_y, mode='lines+markers', name='预测销售数量', line=dict(dash='dash', color='orange')))
            fig_forecast.update_layout(title='月度销售数量预测', xaxis_title='月份', yaxis_title='销售数量', margin=dict(l=20, r=20, t=40, b=20), autosize=True, width=None, height=400)
            visualizations['sales_forecast'] = pio.to_html(fig_forecast, full_html=False, include_plotlyjs=True)
        else:
            visualizations['sales_forecast'] = '<div>历史数据不足，无法预测</div>'
    except Exception as e:
        print(f"生成销售预测图失败: {e}")
        visualizations['sales_forecast'] = f'<div>生成销售预测图失败: {e}</div>'

    return visualizations


def import_excel_to_db():
    """将Excel数据导入到数据库"""
    try:
        # 检查数据库中是否已有数据
        existing_count = SalesData.query.count()
        if existing_count > 0:
            print(f"数据库中已有 {existing_count} 条记录，跳过导入")
            return True
        # 从Excel加载数据
        raw_data = load_data_from_excel()
        if raw_data.empty:
            print("Excel文件为空或不存在")
            return False
        # 列名映射
        column_map = {
            '购药时间': 'purchase_time',
            '社保卡号': 'social_security',
            '商品编码': 'product_code',
            '商品名称': 'product_name',
            '销售数量': 'quantity',
            '应收金额': 'amount_receivable',
            '实收金额': 'amount_received'
        }
        for zh, en in column_map.items():
            if zh in raw_data.columns:
                raw_data.rename(columns={zh: en}, inplace=True)
        # 检查所有必需列
        required_cols = ['purchase_time', 'social_security', 'product_name', 'quantity', 'amount_receivable', 'amount_received']
        for col in required_cols:
            if col not in raw_data.columns:
                print(f"缺少列: {col}")
                return False
        # 清洗数据
        cleaned_data = clean_data(raw_data)
        if cleaned_data.empty:
            print("清洗后数据为空")
            return False
        # 导入到数据库
        success_count = 0
        for _, row in cleaned_data.iterrows():
            try:
                purchase_time = row.get('purchase_time', None)
                if purchase_time:
                    purchase_time = pd.to_datetime(purchase_time).date()
                record = SalesData(
                    purchase_time=purchase_time,
                    social_security=str(row.get('social_security', '')) if row.get('social_security', None) is not None else None,
                    product_code=str(row.get('product_code', '')) if row.get('product_code', None) is not None else None,
                    product_name=str(row.get('product_name', '')) if row.get('product_name', None) is not None else None,
                    quantity=Decimal(str(row.get('quantity', 0))) if row.get('quantity', None) is not None else Decimal('0'),
                    amount_receivable=Decimal(str(row.get('amount_receivable', 0))) if row.get('amount_receivable', None) is not None else Decimal('0'),
                    amount_received=Decimal(str(row.get('amount_received', 0))) if row.get('amount_received', None) is not None else Decimal('0')
                )
                db.session.add(record)
                success_count += 1
            except Exception as e:
                print(f"导入记录失败: {e}")
                continue
        db.session.commit()
        print(f"成功导入 {success_count} 条记录到数据库")
        return True
    except Exception as e:
        db.session.rollback()
        print(f"导入数据失败: {e}")
        return False


def get_purchase_suggestions_from_mysql():
    """
    查询MySQL数据库，返回每种药品的AI进货建议。
    返回值为列表，每项为dict: {product_code, product_name, sold_2024, current_stock, suggested_purchase}
    """
    try:
        conn = pymysql.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE,
            charset='utf8mb4'
        )
        cursor = conn.cursor()
        # 2024年全年时间范围
        start_date = '2024-01-01'
        end_date = '2024-12-31'
        # 查询2024年全年每种药品的销售总量，确保日期类型兼容
        cursor.execute('''
            SELECT product_code, product_name, SUM(quantity) as total_sold
            FROM sales_data
            WHERE DATE(purchase_time) >= %s AND DATE(purchase_time) <= %s
            GROUP BY product_code, product_name
        ''', (start_date, end_date))
        sales_data = cursor.fetchall()
        print('sales_data:', sales_data)
        # 查询所有药品当前库存
        cursor.execute('SELECT id, name, stock FROM drugs')
        drugs_data = cursor.fetchall()
        print('drugs_data:', drugs_data)
        # 构建药品库存字典，key为product_code或name
        stock_dict = {}
        for drug in drugs_data:
            stock_dict[drug[1]] = drug[2]
        suggestions = []
        for product_code, product_name, total_sold in sales_data:
            if total_sold is None:
                total_sold = 0
            current_stock = stock_dict.get(product_name, 0)
            try:
                suggested = max(float(total_sold) - float(current_stock), 0)
            except Exception as e:
                print(f"数据异常: {product_name}, total_sold={total_sold}, current_stock={current_stock}, 错误: {e}")
                suggested = 0
            try:
                sold_2024 = float(total_sold)
            except Exception as e:
                print(f"total_sold转float失败: {total_sold}, 错误: {e}")
                sold_2024 = 0
            try:
                current_stock_int = int(current_stock)
            except Exception as e:
                print(f"current_stock转int失败: {current_stock}, 错误: {e}")
                current_stock_int = 0
            try:
                suggested_purchase = int(round(suggested))
            except Exception as e:
                print(f"suggested转int失败: {suggested}, 错误: {e}")
                suggested_purchase = 0
            # 只保留进货量大于0的建议
            if suggested_purchase > 0:
                suggestions.append({
                    'product_code': product_code,
                    'product_name': product_name,
                    'sold_2024': sold_2024,
                    'current_stock': current_stock_int,
                    'suggested_purchase': suggested_purchase
                })
        cursor.close()
        conn.close()
        print('AI进货建议:', suggestions)
        return suggestions
    except Exception as e:
        import traceback
        print('AI进货建议获取异常:', e)
        traceback.print_exc()
        return []


def main():
    """主函数"""
    # 首先尝试导入Excel数据到数据库
    import_excel_to_db()
    
    # 从数据库加载数据
    data = load_data_from_db()
    
    if data.empty:
        print("没有可分析的数据！")
        return pd.DataFrame(), {}, {}
    
    # 数据分析
    analysis_results = analyze_data(data)
    
    # 数据可视化
    visualizations = visualize_data(data, analysis_results)
    
    print("\n药品销售数据分析完成！")
    return data, analysis_results, visualizations


if __name__ == "__main__":
    main() 
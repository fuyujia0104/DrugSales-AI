
"""分析功能相关路由"""
from flask import Blueprint, render_template, send_file, make_response
from flask_login import login_required
from datetime import datetime
import traceback
import io
import pandas as pd

analysis_bp = Blueprint('analysis', __name__)

@analysis_bp.route('/analysis')
@login_required
def analysis():
    """销售分析页面"""
    try:
        import services.sales_analysis_db as sales_analysis_db
        from services.sales_analysis_db import get_purchase_suggestions_from_mysql

        # 执行分析（会自动从数据库加载数据）
        data, results, visualizations = sales_analysis_db.main()
        # 获取AI进货建议
        purchase_suggestions = get_purchase_suggestions_from_mysql()
        # 准备展示数据
        context = {
            'results': results,
            'visualizations': visualizations,
            'sample_data': data.head(10).to_dict('records') if not data.empty else [],
            'now': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'purchase_suggestions': purchase_suggestions
        }
        return render_template('analysis.html', **context)
    except Exception as e:
        error_traceback = traceback.format_exc()
        print(f"分析过程中发生错误: {error_traceback}")
        return f"<h2>分析过程中发生错误</h2><pre>{error_traceback}</pre>", 500

@analysis_bp.route('/export_report/excel')
@login_required
def export_report_excel():
    """导出Excel报告"""
    import services.sales_analysis_db as sales_analysis_db

    # 获取分析数据
    data, results, visualizations = sales_analysis_db.main()
    # 畅销/滞销药品排行
    best_sellers = data.groupby('product_name')['quantity'].sum().sort_values(ascending=False).head(10).reset_index()
    worst_sellers = data.groupby('product_name')['quantity'].sum().sort_values(ascending=True).head(10).reset_index()
    # 月度销售数据
    data['month'] = pd.to_datetime(data['purchase_time']).dt.to_period('M')
    monthly = data.groupby('month')['quantity'].sum().reset_index()
    # 写入Excel
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        best_sellers.to_excel(writer, index=False, sheet_name='畅销药品排行')
        worst_sellers.to_excel(writer, index=False, sheet_name='滞销药品排行')
        monthly.to_excel(writer, index=False, sheet_name='月度销售数量')
    output.seek(0)
    return send_file(output, as_attachment=True, download_name='分析报告.xlsx', mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

@analysis_bp.route('/purchase_suggestions')
@login_required
def purchase_suggestions():
    """进货建议页面"""
    from services.sales_analysis_db import get_purchase_suggestions_from_mysql
    suggestions = get_purchase_suggestions_from_mysql()
    return render_template('purchase_suggestions.html', suggestions=suggestions)

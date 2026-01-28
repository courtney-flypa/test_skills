#!/usr/bin/env python3
"""
早餐店損益分析器
分析每日/每週/每月損益狀況
"""

import json
import argparse
import sys
from datetime import datetime
from typing import Dict, List, Optional
from collections import defaultdict


def load_sales_data(file_path: str) -> Dict:
    """載入銷售資料"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"錯誤：找不到檔案 {file_path}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"錯誤：{file_path} 不是有效的 JSON 檔案", file=sys.stderr)
        sys.exit(1)


def calculate_period_data(data: Dict, period: str) -> Dict:
    """
    計算指定期間的損益數據
    
    Args:
        data: 銷售資料
        period: 期間類型 (daily/weekly/monthly)
    
    Returns:
        損益數據字典
    """
    if period == 'daily':
        return calculate_daily_data(data)
    elif period == 'weekly':
        return calculate_weekly_data(data)
    elif period == 'monthly':
        return calculate_monthly_data(data)
    else:
        print(f"錯誤：不支援的期間類型 '{period}'", file=sys.stderr)
        sys.exit(1)


def calculate_daily_data(data: Dict) -> Dict:
    """計算每日數據"""
    days = data.get('days', [])
    if not days:
        print("錯誤：資料中沒有 'days' 欄位", file=sys.stderr)
        sys.exit(1)
    
    # 彙總所有日期的數據
    total_revenue = sum(day.get('revenue', 0) for day in days)
    total_ingredient_cost = sum(day.get('ingredient_cost', 0) for day in days)
    total_labor_cost = sum(day.get('labor_cost', 0) for day in days)
    total_overhead = sum(day.get('overhead', 0) for day in days)
    total_customers = sum(day.get('customers', 0) for day in days)
    
    return {
        'period': 'daily',
        'period_count': len(days),
        'revenue': total_revenue,
        'ingredient_cost': total_ingredient_cost,
        'labor_cost': total_labor_cost,
        'overhead': total_overhead,
        'customers': total_customers
    }


def calculate_weekly_data(data: Dict) -> Dict:
    """計算每週數據"""
    weeks = data.get('weeks', [])
    if not weeks:
        print("錯誤：資料中沒有 'weeks' 欄位", file=sys.stderr)
        sys.exit(1)
    
    total_revenue = sum(week.get('revenue', 0) for week in weeks)
    total_ingredient_cost = sum(week.get('ingredient_cost', 0) for week in weeks)
    total_labor_cost = sum(week.get('labor_cost', 0) for week in weeks)
    total_overhead = sum(week.get('overhead', 0) for week in weeks)
    total_customers = sum(week.get('customers', 0) for week in weeks)
    
    return {
        'period': 'weekly',
        'period_count': len(weeks),
        'revenue': total_revenue,
        'ingredient_cost': total_ingredient_cost,
        'labor_cost': total_labor_cost,
        'overhead': total_overhead,
        'customers': total_customers
    }


def calculate_monthly_data(data: Dict) -> Dict:
    """計算每月數據"""
    months = data.get('months', [])
    if not months:
        print("錯誤：資料中沒有 'months' 欄位", file=sys.stderr)
        sys.exit(1)
    
    total_revenue = sum(month.get('revenue', 0) for month in months)
    total_ingredient_cost = sum(month.get('ingredient_cost', 0) for month in months)
    total_labor_cost = sum(month.get('labor_cost', 0) for month in months)
    total_overhead = sum(month.get('overhead', 0) for month in months)
    total_customers = sum(month.get('customers', 0) for month in months)
    
    return {
        'period': 'monthly',
        'period_count': len(months),
        'revenue': total_revenue,
        'ingredient_cost': total_ingredient_cost,
        'labor_cost': total_labor_cost,
        'overhead': total_overhead,
        'customers': total_customers
    }


def calculate_profit_metrics(period_data: Dict) -> Dict:
    """計算利潤指標"""
    revenue = period_data['revenue']
    ingredient_cost = period_data['ingredient_cost']
    labor_cost = period_data['labor_cost']
    overhead = period_data['overhead']
    customers = period_data['customers']
    
    total_cost = ingredient_cost + labor_cost + overhead
    gross_profit = revenue - ingredient_cost
    net_profit = revenue - total_cost
    
    # 計算比率
    gross_margin = (gross_profit / revenue * 100) if revenue > 0 else 0
    net_margin = (net_profit / revenue * 100) if revenue > 0 else 0
    ingredient_cost_ratio = (ingredient_cost / revenue * 100) if revenue > 0 else 0
    labor_cost_ratio = (labor_cost / revenue * 100) if revenue > 0 else 0
    overhead_ratio = (overhead / revenue * 100) if revenue > 0 else 0
    
    # 客單價
    avg_order_value = revenue / customers if customers > 0 else 0
    
    return {
        'gross_profit': gross_profit,
        'net_profit': net_profit,
        'gross_margin': gross_margin,
        'net_margin': net_margin,
        'ingredient_cost_ratio': ingredient_cost_ratio,
        'labor_cost_ratio': labor_cost_ratio,
        'overhead_ratio': overhead_ratio,
        'avg_order_value': avg_order_value
    }


def format_currency(amount: float) -> str:
    """格式化金額"""
    return f"${amount:,.0f}"


def print_profit_report(period_data: Dict, metrics: Dict):
    """輸出損益報告"""
    period_name = {
        'daily': '每日',
        'weekly': '每週',
        'monthly': '每月'
    }.get(period_data['period'], period_data['period'])
    
    print("\n" + "="*70)
    print(f"{period_name}損益分析報告")
    print("="*70)
    
    print(f"\n【期間資訊】")
    print(f"  分析期間數：{period_data['period_count']}")
    print(f"  總顧客數：{period_data['customers']:,}")
    
    print(f"\n【收入】")
    print(f"  總收入：{format_currency(period_data['revenue']):>50s}")
    
    print(f"\n【成本結構】")
    print(f"  食材成本：{format_currency(period_data['ingredient_cost']):>50s} "
          f"({metrics['ingredient_cost_ratio']:.1f}%)")
    print(f"  人力成本：{format_currency(period_data['labor_cost']):>50s} "
          f"({metrics['labor_cost_ratio']:.1f}%)")
    print(f"  固定成本：{format_currency(period_data['overhead']):>50s} "
          f"({metrics['overhead_ratio']:.1f}%)")
    print(f"  總成本：{format_currency(period_data['ingredient_cost'] + period_data['labor_cost'] + period_data['overhead']):>52s}")
    
    print(f"\n【利潤分析】")
    print(f"  毛利：{format_currency(metrics['gross_profit']):>54s}")
    print(f"  毛利率：{metrics['gross_margin']:.1f}%")
    print(f"  淨利：{format_currency(metrics['net_profit']):>54s}")
    print(f"  淨利率：{metrics['net_margin']:.1f}%")
    
    print(f"\n【關鍵指標】")
    print(f"  客單價：{format_currency(metrics['avg_order_value']):>54s}")
    
    # 評估
    print(f"\n【評估】")
    if metrics['gross_margin'] >= 65:
        print("  ✓ 毛利率良好（≥65%）")
    elif metrics['gross_margin'] >= 60:
        print("  ⚠ 毛利率尚可（60-65%），建議優化")
    else:
        print("  ✗ 毛利率偏低（<60%），需要改善")
    
    if metrics['net_margin'] >= 15:
        print("  ✓ 淨利率良好（≥15%）")
    elif metrics['net_margin'] >= 10:
        print("  ⚠ 淨利率尚可（10-15%），建議優化")
    else:
        print("  ✗ 淨利率偏低（<10%），需要改善")
    
    if metrics['ingredient_cost_ratio'] <= 35:
        print("  ✓ 食材成本率正常（≤35%）")
    else:
        print("  ✗ 食材成本率過高（>35%），需要控制")
    
    if metrics['labor_cost_ratio'] <= 25:
        print("  ✓ 人力成本率正常（≤25%）")
    else:
        print("  ✗ 人力成本率過高（>25%），需要優化")
    
    print("="*70 + "\n")


def generate_html_report(period_data: Dict, metrics: Dict, output_path: str):
    """生成 HTML 報告"""
    period_name = {
        'daily': '每日',
        'weekly': '每週',
        'monthly': '每月'
    }.get(period_data['period'], period_data['period'])
    
    html = f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{period_name}損益分析報告</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 3px solid #4CAF50;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #555;
            margin-top: 30px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #4CAF50;
            color: white;
        }}
        .positive {{
            color: #4CAF50;
            font-weight: bold;
        }}
        .negative {{
            color: #f44336;
            font-weight: bold;
        }}
        .metric {{
            display: inline-block;
            margin: 10px 20px 10px 0;
            padding: 15px;
            background: #f9f9f9;
            border-left: 4px solid #4CAF50;
            min-width: 150px;
        }}
        .metric-value {{
            font-size: 24px;
            font-weight: bold;
            color: #333;
        }}
        .metric-label {{
            font-size: 14px;
            color: #666;
            margin-top: 5px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{period_name}損益分析報告</h1>
        
        <h2>期間資訊</h2>
        <p>分析期間數：{period_data['period_count']}</p>
        <p>總顧客數：{period_data['customers']:,}</p>
        
        <h2>收入與成本</h2>
        <table>
            <tr>
                <th>項目</th>
                <th>金額</th>
                <th>占比</th>
            </tr>
            <tr>
                <td>總收入</td>
                <td>{format_currency(period_data['revenue'])}</td>
                <td>100.0%</td>
            </tr>
            <tr>
                <td>食材成本</td>
                <td>{format_currency(period_data['ingredient_cost'])}</td>
                <td>{metrics['ingredient_cost_ratio']:.1f}%</td>
            </tr>
            <tr>
                <td>人力成本</td>
                <td>{format_currency(period_data['labor_cost'])}</td>
                <td>{metrics['labor_cost_ratio']:.1f}%</td>
            </tr>
            <tr>
                <td>固定成本</td>
                <td>{format_currency(period_data['overhead'])}</td>
                <td>{metrics['overhead_ratio']:.1f}%</td>
            </tr>
            <tr>
                <td><strong>總成本</strong></td>
                <td><strong>{format_currency(period_data['ingredient_cost'] + period_data['labor_cost'] + period_data['overhead'])}</strong></td>
                <td><strong>{(metrics['ingredient_cost_ratio'] + metrics['labor_cost_ratio'] + metrics['overhead_ratio']):.1f}%</strong></td>
            </tr>
        </table>
        
        <h2>關鍵指標</h2>
        <div class="metric">
            <div class="metric-value">{format_currency(metrics['gross_profit'])}</div>
            <div class="metric-label">毛利</div>
        </div>
        <div class="metric">
            <div class="metric-value">{metrics['gross_margin']:.1f}%</div>
            <div class="metric-label">毛利率</div>
        </div>
        <div class="metric">
            <div class="metric-value">{format_currency(metrics['net_profit'])}</div>
            <div class="metric-label">淨利</div>
        </div>
        <div class="metric">
            <div class="metric-value">{metrics['net_margin']:.1f}%</div>
            <div class="metric-label">淨利率</div>
        </div>
        <div class="metric">
            <div class="metric-value">{format_currency(metrics['avg_order_value'])}</div>
            <div class="metric-label">客單價</div>
        </div>
        
        <h2>評估建議</h2>
        <ul>
"""
    
    if metrics['gross_margin'] >= 65:
        html += "<li class='positive'>✓ 毛利率良好（≥65%）</li>"
    elif metrics['gross_margin'] >= 60:
        html += "<li>⚠ 毛利率尚可（60-65%），建議優化</li>"
    else:
        html += "<li class='negative'>✗ 毛利率偏低（<60%），需要改善</li>"
    
    if metrics['net_margin'] >= 15:
        html += "<li class='positive'>✓ 淨利率良好（≥15%）</li>"
    elif metrics['net_margin'] >= 10:
        html += "<li>⚠ 淨利率尚可（10-15%），建議優化</li>"
    else:
        html += "<li class='negative'>✗ 淨利率偏低（<10%），需要改善</li>"
    
    html += """
        </ul>
        
        <p style="margin-top: 30px; color: #666; font-size: 12px;">
            報告生成時間：""" + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """
        </p>
    </div>
</body>
</html>
"""
    
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"\nHTML 報告已生成：{output_path}")
    except Exception as e:
        print(f"錯誤：無法寫入檔案 {output_path}: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='早餐店損益分析器 - 分析每日/每週/每月損益狀況'
    )
    parser.add_argument(
        '--period',
        required=True,
        choices=['daily', 'weekly', 'monthly'],
        help='分析期間（daily/weekly/monthly）'
    )
    parser.add_argument(
        '--data',
        required=True,
        help='銷售資料 JSON 檔案路徑'
    )
    parser.add_argument(
        '--output',
        help='HTML 報告輸出路徑（可選）'
    )
    
    args = parser.parse_args()
    
    # 載入資料
    data = load_sales_data(args.data)
    
    # 計算期間數據
    period_data = calculate_period_data(data, args.period)
    
    # 計算指標
    metrics = calculate_profit_metrics(period_data)
    
    # 輸出報告
    print_profit_report(period_data, metrics)
    
    # 生成 HTML 報告（如果指定）
    if args.output:
        generate_html_report(period_data, metrics, args.output)


if __name__ == '__main__':
    main()

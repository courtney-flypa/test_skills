#!/usr/bin/env python3
"""
早餐店庫存追蹤器
追蹤庫存、計算進貨需求、預警低庫存
"""

import json
import argparse
import sys
from typing import Dict, List, Optional
from datetime import datetime, timedelta


def load_inventory(file_path: str = 'inventory.json') -> Dict:
    """載入庫存資料"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"警告：找不到庫存檔案 {file_path}，使用空庫存", file=sys.stderr)
        return {'items': []}
    except json.JSONDecodeError:
        print(f"錯誤：{file_path} 不是有效的 JSON 檔案", file=sys.stderr)
        sys.exit(1)


def load_forecast(file_path: str) -> Dict:
    """載入銷售預測資料"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"錯誤：找不到預測檔案 {file_path}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"錯誤：{file_path} 不是有效的 JSON 檔案", file=sys.stderr)
        sys.exit(1)


def check_low_inventory(inventory: Dict, threshold: float = 0.2) -> List[Dict]:
    """
    檢查低庫存項目
    
    Args:
        inventory: 庫存資料
        threshold: 低庫存閾值（相對於最大庫存的比例）
    
    Returns:
        低庫存項目列表
    """
    low_items = []
    items = inventory.get('items', [])
    
    for item in items:
        current = item.get('current', 0)
        max_stock = item.get('max_stock', 1)
        
        if max_stock > 0:
            ratio = current / max_stock
            if ratio <= threshold:
                low_items.append({
                    'name': item.get('name', '未知'),
                    'current': current,
                    'max_stock': max_stock,
                    'ratio': ratio,
                    'unit': item.get('unit', '')
                })
    
    return low_items


def calculate_reorder_quantity(item: Dict, forecast: Dict, 
                              safety_factor: float = 1.5) -> float:
    """
    計算進貨數量
    
    Args:
        item: 庫存項目
        forecast: 銷售預測資料
        safety_factor: 安全係數
    
    Returns:
        建議進貨數量
    """
    item_name = item.get('name', '')
    current = item.get('current', 0)
    max_stock = item.get('max_stock', 0)
    
    # 從預測資料取得每日用量
    daily_usage = 0
    if 'forecast' in forecast:
        for fc_item in forecast['forecast']:
            if fc_item.get('name') == item_name:
                daily_usage = fc_item.get('daily_usage', 0)
                break
    
    # 計算安全庫存（假設需要 3 天用量）
    days_of_stock = 3
    safety_stock = daily_usage * days_of_stock * safety_factor
    
    # 計算建議進貨量
    target_stock = max_stock * 0.8  # 目標庫存為最大庫存的 80%
    reorder_qty = max(0, target_stock - current)
    
    # 如果當前庫存低於安全庫存，增加進貨量
    if current < safety_stock:
        reorder_qty = max(reorder_qty, safety_stock - current)
    
    return reorder_qty


def print_inventory_check(inventory: Dict, threshold: float = 0.2):
    """輸出庫存檢查結果"""
    items = inventory.get('items', [])
    low_items = check_low_inventory(inventory, threshold)
    
    print("\n" + "="*70)
    print("庫存檢查報告")
    print("="*70)
    
    if not items:
        print("\n目前沒有庫存資料")
        return
    
    print(f"\n總項目數：{len(items)}")
    print(f"低庫存項目（<{threshold*100:.0f}%）：{len(low_items)}")
    
    if low_items:
        print("\n【低庫存預警】")
        print("-" * 70)
        print(f"{'品項名稱':<20} {'當前庫存':>15} {'最大庫存':>15} {'庫存比例':>15}")
        print("-" * 70)
        for item in low_items:
            print(f"{item['name']:<20} "
                  f"{item['current']:>10.2f} {item['unit']:<4} "
                  f"{item['max_stock']:>10.2f} {item['unit']:<4} "
                  f"{item['ratio']*100:>10.1f}%")
        print("-" * 70)
    else:
        print("\n✓ 所有項目庫存充足")
    
    print("\n【完整庫存明細】")
    print("-" * 70)
    print(f"{'品項名稱':<20} {'當前庫存':>15} {'最大庫存':>15} {'庫存比例':>15} {'狀態':>10}")
    print("-" * 70)
    for item in items:
        current = item.get('current', 0)
        max_stock = item.get('max_stock', 1)
        unit = item.get('unit', '')
        ratio = current / max_stock if max_stock > 0 else 0
        
        if ratio <= threshold:
            status = "⚠ 低庫存"
        elif ratio >= 0.8:
            status = "✓ 充足"
        else:
            status = "正常"
        
        print(f"{item.get('name', '未知'):<20} "
              f"{current:>10.2f} {unit:<4} "
              f"{max_stock:>10.2f} {unit:<4} "
              f"{ratio*100:>10.1f}% "
              f"{status:>10}")
    print("="*70 + "\n")


def print_reorder_suggestions(inventory: Dict, forecast: Dict, 
                              safety_factor: float = 1.5):
    """輸出進貨建議"""
    items = inventory.get('items', [])
    
    print("\n" + "="*70)
    print("進貨需求建議")
    print("="*70)
    
    reorder_items = []
    for item in items:
        reorder_qty = calculate_reorder_quantity(item, forecast, safety_factor)
        if reorder_qty > 0:
            reorder_items.append({
                'name': item.get('name', '未知'),
                'current': item.get('current', 0),
                'reorder_qty': reorder_qty,
                'unit': item.get('unit', ''),
                'unit_price': item.get('unit_price', 0)
            })
    
    if not reorder_items:
        print("\n✓ 目前無需進貨，所有項目庫存充足")
        return
    
    print(f"\n建議進貨項目數：{len(reorder_items)}")
    print("\n【進貨建議明細】")
    print("-" * 70)
    print(f"{'品項名稱':<20} {'當前庫存':>15} {'建議進貨':>15} {'單價':>15} {'小計':>15}")
    print("-" * 70)
    
    total_cost = 0
    for item in reorder_items:
        cost = item['reorder_qty'] * item['unit_price']
        total_cost += cost
        print(f"{item['name']:<20} "
              f"{item['current']:>10.2f} {item['unit']:<4} "
              f"{item['reorder_qty']:>10.2f} {item['unit']:<4} "
              f"${item['unit_price']:>10,.0f} "
              f"${cost:>12,.0f}")
    
    print("-" * 70)
    print(f"{'總計':<20} {'':>15} {'':>15} {'':>15} ${total_cost:>12,.0f}")
    print("="*70 + "\n")


def generate_html_report(inventory: Dict, output_path: str, 
                         threshold: float = 0.2):
    """生成 HTML 庫存報告"""
    items = inventory.get('items', [])
    low_items = check_low_inventory(inventory, threshold)
    
    html = f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>庫存報告</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 3px solid #2196F3;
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
            background-color: #2196F3;
            color: white;
        }}
        .warning {{
            color: #f44336;
            font-weight: bold;
        }}
        .normal {{
            color: #4CAF50;
        }}
        .low {{
            background-color: #ffebee;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>庫存報告</h1>
        
        <h2>庫存概況</h2>
        <p>總項目數：{len(items)}</p>
        <p>低庫存項目（<{threshold*100:.0f}%）：<span class="warning">{len(low_items)}</span></p>
"""
    
    if low_items:
        html += """
        <h2>低庫存預警</h2>
        <table>
            <tr>
                <th>品項名稱</th>
                <th>當前庫存</th>
                <th>最大庫存</th>
                <th>庫存比例</th>
            </tr>
"""
        for item in low_items:
            html += f"""
            <tr class="low">
                <td>{item['name']}</td>
                <td>{item['current']:.2f} {item['unit']}</td>
                <td>{item['max_stock']:.2f} {item['unit']}</td>
                <td class="warning">{item['ratio']*100:.1f}%</td>
            </tr>
"""
        html += """
        </table>
"""
    
    html += """
        <h2>完整庫存明細</h2>
        <table>
            <tr>
                <th>品項名稱</th>
                <th>當前庫存</th>
                <th>最大庫存</th>
                <th>庫存比例</th>
                <th>狀態</th>
            </tr>
"""
    
    for item in items:
        current = item.get('current', 0)
        max_stock = item.get('max_stock', 1)
        unit = item.get('unit', '')
        ratio = current / max_stock if max_stock > 0 else 0
        
        if ratio <= threshold:
            status = '<span class="warning">⚠ 低庫存</span>'
            row_class = 'class="low"'
        elif ratio >= 0.8:
            status = '<span class="normal">✓ 充足</span>'
            row_class = ''
        else:
            status = '正常'
            row_class = ''
        
        html += f"""
            <tr {row_class}>
                <td>{item.get('name', '未知')}</td>
                <td>{current:.2f} {unit}</td>
                <td>{max_stock:.2f} {unit}</td>
                <td>{ratio*100:.1f}%</td>
                <td>{status}</td>
            </tr>
"""
    
    html += f"""
        </table>
        
        <p style="margin-top: 30px; color: #666; font-size: 12px;">
            報告生成時間：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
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
        description='早餐店庫存追蹤器 - 追蹤庫存、計算進貨需求、預警低庫存'
    )
    parser.add_argument(
        '--check',
        action='store_true',
        help='檢查當前庫存'
    )
    parser.add_argument(
        '--threshold',
        type=float,
        default=0.2,
        help='低庫存閾值（0-1之間），預設 0.2 (20%%)'
    )
    parser.add_argument(
        '--reorder',
        action='store_true',
        help='計算進貨需求'
    )
    parser.add_argument(
        '--forecast',
        help='銷售預測 JSON 檔案路徑（用於計算進貨需求）'
    )
    parser.add_argument(
        '--safety',
        type=float,
        default=1.5,
        help='安全係數，預設 1.5'
    )
    parser.add_argument(
        '--report',
        action='store_true',
        help='生成庫存報告'
    )
    parser.add_argument(
        '--output',
        help='報告輸出路徑（HTML 格式）'
    )
    parser.add_argument(
        '--inventory',
        default='inventory.json',
        help='庫存資料 JSON 檔案路徑，預設 inventory.json'
    )
    
    args = parser.parse_args()
    
    # 驗證參數
    if args.threshold <= 0 or args.threshold >= 1:
        print("錯誤：低庫存閾值必須在 0 到 1 之間", file=sys.stderr)
        sys.exit(1)
    
    # 載入庫存資料
    inventory = load_inventory(args.inventory)
    
    # 執行操作
    if args.check:
        print_inventory_check(inventory, args.threshold)
    
    if args.reorder:
        if not args.forecast:
            print("錯誤：計算進貨需求需要提供 --forecast 參數", file=sys.stderr)
            sys.exit(1)
        forecast = load_forecast(args.forecast)
        print_reorder_suggestions(inventory, forecast, args.safety)
    
    if args.report:
        if not args.output:
            print("錯誤：生成報告需要提供 --output 參數", file=sys.stderr)
            sys.exit(1)
        generate_html_report(inventory, args.output, args.threshold)
    
    # 如果沒有指定任何操作，預設執行檢查
    if not (args.check or args.reorder or args.report):
        print_inventory_check(inventory, args.threshold)


if __name__ == '__main__':
    main()

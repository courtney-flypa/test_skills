#!/usr/bin/env python3
"""
早餐店成本計算器
計算單品成本並建議定價
"""

import json
import argparse
import sys
from typing import Dict, List, Optional


def load_ingredients(file_path: str) -> Dict:
    """載入食材資料"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"錯誤：找不到檔案 {file_path}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"錯誤：{file_path} 不是有效的 JSON 檔案", file=sys.stderr)
        sys.exit(1)


def calculate_item_cost(item_name: str, ingredients: Dict, 
                        labor_cost: float = 0.0, 
                        overhead_cost: float = 0.0) -> Dict:
    """
    計算單品成本
    
    Args:
        item_name: 品項名稱
        ingredients: 食材資料字典
        labor_cost: 人工成本（元）
        overhead_cost: 固定成本分攤（元）
    
    Returns:
        包含成本明細的字典
    """
    if item_name not in ingredients:
        print(f"錯誤：找不到品項 '{item_name}'", file=sys.stderr)
        sys.exit(1)
    
    item_data = ingredients[item_name]
    ingredient_list = item_data.get('ingredients', [])
    
    # 計算食材成本
    total_ingredient_cost = 0.0
    ingredient_details = []
    
    for ing in ingredient_list:
        name = ing.get('name', '')
        quantity = ing.get('quantity', 0)
        unit_price = ing.get('unit_price', 0)
        cost = quantity * unit_price
        total_ingredient_cost += cost
        ingredient_details.append({
            'name': name,
            'quantity': quantity,
            'unit_price': unit_price,
            'cost': cost
        })
    
    # 總成本
    total_cost = total_ingredient_cost + labor_cost + overhead_cost
    
    return {
        'item_name': item_name,
        'ingredient_cost': total_ingredient_cost,
        'labor_cost': labor_cost,
        'overhead_cost': overhead_cost,
        'total_cost': total_cost,
        'ingredient_details': ingredient_details
    }


def suggest_price(total_cost: float, target_margin: float = 0.65) -> float:
    """
    根據目標毛利率建議售價
    
    Args:
        total_cost: 總成本
        target_margin: 目標毛利率（0-1之間）
    
    Returns:
        建議售價
    """
    if target_margin >= 1.0:
        print("錯誤：毛利率不能大於或等於 100%", file=sys.stderr)
        sys.exit(1)
    
    return total_cost / (1 - target_margin)


def format_price(price: float) -> str:
    """格式化價格顯示"""
    return f"${price:,.0f}"


def print_detailed_report(cost_data: Dict, target_margin: float = 0.65):
    """輸出詳細報告"""
    print("\n" + "="*60)
    print(f"成本分析報告：{cost_data['item_name']}")
    print("="*60)
    
    print("\n【食材成本明細】")
    print("-" * 60)
    for detail in cost_data['ingredient_details']:
        print(f"  {detail['name']:20s} "
              f"{detail['quantity']:6.2f} × "
              f"{format_price(detail['unit_price']):>8s} = "
              f"{format_price(detail['cost']):>8s}")
    
    print("-" * 60)
    print(f"  食材成本小計：{format_price(cost_data['ingredient_cost']):>40s}")
    
    if cost_data['labor_cost'] > 0:
        print(f"  人工成本：{format_price(cost_data['labor_cost']):>45s}")
    
    if cost_data['overhead_cost'] > 0:
        print(f"  固定成本分攤：{format_price(cost_data['overhead_cost']):>40s}")
    
    print("=" * 60)
    print(f"  總成本：{format_price(cost_data['total_cost']):>47s}")
    
    suggested_price = suggest_price(cost_data['total_cost'], target_margin)
    actual_margin = (suggested_price - cost_data['total_cost']) / suggested_price
    
    print("\n【定價建議】")
    print("-" * 60)
    print(f"  目標毛利率：{target_margin*100:.1f}%")
    print(f"  建議售價：{format_price(suggested_price):>47s}")
    print(f"  實際毛利率：{actual_margin*100:.1f}%")
    print(f"  預期利潤：{format_price(suggested_price - cost_data['total_cost']):>47s}")
    print("="*60 + "\n")


def print_simple_report(cost_data: Dict, target_margin: float = 0.65):
    """輸出簡要報告"""
    suggested_price = suggest_price(cost_data['total_cost'], target_margin)
    
    print(f"\n品項：{cost_data['item_name']}")
    print(f"總成本：{format_price(cost_data['total_cost'])}")
    print(f"建議售價（毛利率 {target_margin*100:.1f}%）：{format_price(suggested_price)}")


def main():
    parser = argparse.ArgumentParser(
        description='早餐店成本計算器 - 計算單品成本並建議定價'
    )
    parser.add_argument(
        '--item',
        required=True,
        help='品項名稱'
    )
    parser.add_argument(
        '--ingredients',
        required=True,
        help='食材資料 JSON 檔案路徑'
    )
    parser.add_argument(
        '--labor',
        type=float,
        default=0.0,
        help='人工成本（元），預設 0'
    )
    parser.add_argument(
        '--overhead',
        type=float,
        default=0.0,
        help='固定成本分攤（元），預設 0'
    )
    parser.add_argument(
        '--target-margin',
        type=float,
        default=0.65,
        help='目標毛利率（0-1之間），預設 0.65 (65%%)'
    )
    parser.add_argument(
        '--detailed',
        action='store_true',
        help='輸出詳細報告'
    )
    
    args = parser.parse_args()
    
    # 驗證參數
    if args.target_margin <= 0 or args.target_margin >= 1:
        print("錯誤：目標毛利率必須在 0 到 1 之間", file=sys.stderr)
        sys.exit(1)
    
    if args.labor < 0 or args.overhead < 0:
        print("錯誤：成本和分攤不能為負數", file=sys.stderr)
        sys.exit(1)
    
    # 載入食材資料
    ingredients = load_ingredients(args.ingredients)
    
    # 計算成本
    cost_data = calculate_item_cost(
        args.item,
        ingredients,
        args.labor,
        args.overhead
    )
    
    # 輸出報告
    if args.detailed:
        print_detailed_report(cost_data, args.target_margin)
    else:
        print_simple_report(cost_data, args.target_margin)


if __name__ == '__main__':
    main()

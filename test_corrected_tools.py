#!/usr/bin/env python3
"""
测试修正版工具模块
验证所有修正版工具的基本功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_stores_module():
    """测试门店工具模块"""
    print("=== 测试门店工具模块 ===")
    try:
        from tools.stores_corrected import query_nearby_stores, query_store_coupons
        
        # 测试 query-nearby-stores
        print("1. 测试 query-nearby-stores (searchType=1):")
        result = query_nearby_stores(searchType=1, beType=1)
        print(f"  成功: {result['success']}")
        print(f"  状态码: {result['code']}")
        print(f"  消息: {result['message']}")
        print(f"  门店数量: {len(result['data']) if result['data'] else 0}")
        
        print("\n2. 测试 query-nearby-stores (searchType=2, city='上海', keyword='徐家汇'):")
        result = query_nearby_stores(searchType=2, beType=1, city="上海", keyword="徐家汇")
        print(f"  成功: {result['success']}")
        
        print("\n3. 测试 query-store-coupons:")
        result = query_store_coupons(storeCode="VS001", orderType=1)
        print(f"  成功: {result['success']}")
        print(f"  优惠券数量: {len(result['data']) if result['data'] else 0}")
        
        return True
    except Exception as e:
        print(f"  错误: {e}")
        return False

def test_menu_module():
    """测试菜单工具模块"""
    print("\n=== 测试菜单工具模块 ===")
    try:
        from tools.menu_corrected import query_meals, query_meal_detail
        
        print("1. 测试 query-meals:")
        result = query_meals(storeCode="VS001", orderType=1)
        print(f"  成功: {result['success']}")
        if result["success"]:
            data = result["data"]
            print(f"  分类数: {len(data['categories'])}")
            print(f"  餐品数: {len(data['meals'])}")
        
        print("\n2. 测试 query-meal-detail:")
        result = query_meal_detail(code="BG001", orderType=1)
        print(f"  成功: {result['success']}")
        if result["success"]:
            data = result["data"]
            print(f"  餐品编码: {data['code']}")
            print(f"  价格: {data['price']}")
        
        return True
    except Exception as e:
        print(f"  错误: {e}")
        return False

def test_pricing_module():
    """测试价格工具模块"""
    print("\n=== 测试价格工具模块 ===")
    try:
        from tools.pricing_corrected import calculate_price
        
        test_items = [
            {"productCode": "BG001", "quantity": 2},
            {"productCode": "FR001", "quantity": 1}
        ]
        
        print("1. 测试 calculate-price (到店场景):")
        result = calculate_price(storeCode="VS001", orderType=1, items=test_items)
        print(f"  成功: {result['success']}")
        if result["success"]:
            data = result["data"]
            print(f"  商品原价: {data['productOriginalPrice']/100:.2f}元")
            print(f"  总价: {data['price']/100:.2f}元")
        
        print("\n2. 测试 calculate-price (外送场景，带优惠券):")
        test_items_with_coupon = [
            {"productCode": "BG001", "quantity": 1, "couponId": "COUPON001", "couponCode": "CODE001"}
        ]
        result = calculate_price(storeCode="VS001", orderType=2, items=test_items_with_coupon)
        print(f"  成功: {result['success']}")
        
        return True
    except Exception as e:
        print(f"  错误: {e}")
        return False

def test_orders_module():
    """测试订单工具模块"""
    print("\n=== 测试订单工具模块 ===")
    try:
        from tools.orders_corrected import create_order, query_order
        
        test_items = [
            {"productCode": "BG001", "quantity": 1}
        ]
        
        print("1. 测试 create-order (到店场景):")
        result = create_order(
            storeCode="VS001",
            takeWayCode="locker-in",
            orderType=1,
            items=test_items
        )
        print(f"  成功: {result['success']}")
        if result["success"]:
            data = result["data"]
            print(f"  订单ID: {data['orderId']}")
            order_id = data["orderId"]
        
        print("\n2. 测试 query-order:")
        if result["success"]:
            result = query_order(orderId=order_id)
            print(f"  成功: {result['success']}")
            if result["success"]:
                print(f"  订单状态: {result['data']['orderStatus']}")
        
        return True
    except Exception as e:
        print(f"  错误: {e}")
        return False

def test_coupons_module():
    """测试优惠券工具模块"""
    print("\n=== 测试优惠券工具模块 ===")
    try:
        from tools.coupons_corrected import available_coupons, query_my_coupons, auto_bind_coupons
        
        print("1. 测试 available-coupons:")
        result = available_coupons()
        print(f"  成功: {result['success']}")
        if result["success"]:
            print(f"  返回数据长度: {len(result['data'])}字符")
        
        print("\n2. 测试 query-my-coupons:")
        result = query_my_coupons()
        print(f"  成功: {result['success']}")
        
        print("\n3. 测试 auto-bind-coupons:")
        result = auto_bind_coupons()
        print(f"  成功: {result['success']}")
        if result["success"]:
            data = result["data"]
            print(f"  领取数量: {data['boundCount']}")
        
        return True
    except Exception as e:
        print(f"  错误: {e}")
        return False

def main():
    """主测试函数"""
    print("开始测试修正版工具模块...\n")
    
    results = []
    
    results.append(("门店工具", test_stores_module()))
    results.append(("菜单工具", test_menu_module()))
    results.append(("价格工具", test_pricing_module()))
    results.append(("订单工具", test_orders_module()))
    results.append(("优惠券工具", test_coupons_module()))
    
    print("\n" + "="*50)
    print("测试结果汇总:")
    print("="*50)
    
    all_passed = True
    for module_name, passed in results:
        status = "[OK] 通过" if passed else "[FAIL] 失败"
        print(f"{module_name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "="*50)
    if all_passed:
        print("[OK] 所有模块测试通过！")
        return 0
    else:
        print("[FAIL] 部分模块测试失败，请检查日志")
        return 1

if __name__ == "__main__":
    sys.exit(main())
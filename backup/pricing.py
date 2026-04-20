"""
价格计算工具模块
实现 calculate_price 工具，与麦当劳MCP接口对齐
"""

from typing import Dict, Any, List
import random

def calculate_price(
    store_code: str,
    items: List[Dict[str, Any]],
    coupon_ids: List[str] = None
) -> Dict[str, Any]:
    """
    计算订单价格，支持优惠券抵扣
    
    参数:
      store_code: 门店代码
      items: 商品列表，每个商品包含 mealCode, quantity 等字段
      coupon_ids: 优惠券ID列表（可选）
    
    返回:
      符合 {success, data, error} 格式的结果
      其中data结构与麦当劳MCP的calculate_price对齐
    """
    try:
        # 参数验证
        if not store_code:
            return {
                "success": False,
                "data": None,
                "error": "门店代码不能为空"
            }
        
        if not items or len(items) == 0:
            return {
                "success": False,
                "data": None,
                "error": "商品列表不能为空"
            }
        
        # 计算商品总价（简化版）
        # 实际应从菜单数据获取价格，这里使用模拟价格
        items_with_price = []
        subtotal = 0.0
        
        for item in items:
            meal_code = item.get("mealCode", "")
            quantity = item.get("quantity", 1)
            
            # 模拟价格（实际应从菜单查询）
            if meal_code.startswith("BG"):  # 汉堡
                base_price = 25.0
            elif meal_code.startswith("SN"):  # 小食
                base_price = 15.0
            elif meal_code.startswith("DR"):  # 饮品
                base_price = 10.0
            else:
                base_price = 20.0
            
            item_total = base_price * quantity
            subtotal += item_total
            
            # 添加价格信息到商品
            item_with_price = item.copy()
            item_with_price.update({
                "price": base_price,
                "itemTotal": round(item_total, 2)
            })
            items_with_price.append(item_with_price)
        
        # 计算配送费（简化）
        delivery_fee = 3.0 if subtotal < 30.0 else 0.0
        
        # 计算包装费
        packaging_fee = 1.0
        
        # 计算优惠券折扣
        discount_amount = 0.0
        discount_details = []
        
        if coupon_ids and len(coupon_ids) > 0:
            # 简化：每个优惠券减5元，最多减20元
            for coupon_id in coupon_ids[:4]:  # 最多4张优惠券
                discount = 5.0
                discount_amount += discount
                discount_details.append({
                    "couponId": coupon_id,
                    "discountAmount": discount,
                    "discountType": "AMOUNT"
                })
            
            # 限制最大折扣
            max_discount = subtotal * 0.5  # 最多5折
            if discount_amount > max_discount:
                discount_amount = max_discount
        
        # 计算总金额
        total_before_discount = subtotal + delivery_fee + packaging_fee
        final_amount = total_before_discount - discount_amount
        
        # 确保金额不小于0
        if final_amount < 0:
            final_amount = 0.0
        
        # 构建响应结构（对齐麦当劳MCP）
        result_data = {
            "storeCode": store_code,
            "items": items_with_price,
            "priceDetails": {
                "subtotal": round(subtotal, 2),
                "deliveryFee": round(delivery_fee, 2),
                "packagingFee": round(packaging_fee, 2),
                "totalBeforeDiscount": round(total_before_discount, 2),
                "discountAmount": round(discount_amount, 2),
                "finalAmount": round(final_amount, 2)
            },
            "couponDetails": discount_details,
            "currency": "CNY",
            "timestamp": "2024-01-01T00:00:00Z"
        }
        
        return {
            "success": True,
            "data": result_data,
            "error": None
        }
        
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "error": f"计算价格时发生错误: {str(e)}"
        }

def _register_tools():
    """注册本模块的工具到MCP服务器"""
    from server import register_tool
    
    # calculate_price 工具的输入schema
    calculate_price_schema = {
        "type": "object",
        "properties": {
            "store_code": {
                "type": "string",
                "description": "门店代码"
            },
            "items": {
                "type": "array",
                "description": "商品列表",
                "items": {
                    "type": "object",
                    "properties": {
                        "mealCode": {"type": "string"},
                        "quantity": {"type": "integer", "default": 1}
                    },
                    "required": ["mealCode"]
                }
            },
            "coupon_ids": {
                "type": "array",
                "description": "优惠券ID列表",
                "items": {"type": "string"}
            }
        },
        "required": ["store_code", "items"]
    }
    
    register_tool(
        name="calculate_price",
        description="计算订单价格，支持优惠券抵扣，返回详细的价格明细",
        input_schema=calculate_price_schema
    )
    
    print("✓ 注册价格计算工具: calculate_price")

if __name__ == "__main__":
    # 测试代码
    print("测试 pricing.py 工具模块...")
    
    test_items = [
        {"mealCode": "BG001", "quantity": 2},
        {"mealCode": "DR001", "quantity": 1},
        {"mealCode": "SN001", "quantity": 1}
    ]
    
    result = calculate_price(
        store_code="VS001",
        items=test_items,
        coupon_ids=["COUPON001", "COUPON002"]
    )
    
    print(f"成功: {result['success']}")
    if result["success"]:
        data = result["data"]
        price_details = data["priceDetails"]
        
        print(f"门店: {data['storeCode']}")
        print(f"商品数: {len(data['items'])}")
        print(f"小计: {price_details['subtotal']}元")
        print(f"配送费: {price_details['deliveryFee']}元")
        print(f"包装费: {price_details['packagingFee']}元")
        print(f"优惠金额: {price_details['discountAmount']}元")
        print(f"实付金额: {price_details['finalAmount']}元")
        
        if data["couponDetails"]:
            print(f"优惠券明细:")
            for coupon in data["couponDetails"]:
                print(f"  - {coupon['couponId']}: {coupon['discountAmount']}元")
    else:
        print(f"错误: {result['error']}")
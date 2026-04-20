"""
优惠券相关工具模块
实现 available_coupons 工具，与麦当劳MCP接口对齐
"""

import datetime
from typing import Dict, Any, List

# 虚拟优惠券数据
VIRTUAL_COUPONS = [
    {
        "couponId": "COUPON001",
        "title": "新用户专享券",
        "description": "首次下单立减10元",
        "discountType": "AMOUNT",
        "discountValue": 10.0,
        "minOrderAmount": 30.0,
        "validFrom": "2024-01-01T00:00:00Z",
        "validTo": "2024-12-31T23:59:59Z",
        "storeCodes": ["VS001", "VS002", "VS003", "VS004"],
        "usageLimit": 1,
        "status": "AVAILABLE",
        "imageUrl": "https://example.com/images/coupon1.jpg",
        "tags": ["新人专享", "高价值"]
    },
    {
        "couponId": "COUPON002",
        "title": "工作日午餐券",
        "description": "工作日11:00-14:00下单享8折",
        "discountType": "PERCENTAGE",
        "discountValue": 20.0,  # 20% off
        "minOrderAmount": 25.0,
        "validFrom": "2024-01-01T00:00:00Z",
        "validTo": "2024-12-31T23:59:59Z",
        "storeCodes": ["VS001", "VS002", "VS003", "VS004", "VS005"],
        "usageLimit": 5,
        "status": "AVAILABLE",
        "imageUrl": "https://example.com/images/coupon2.jpg",
        "tags": ["工作日", "时段优惠"]
    },
    {
        "couponId": "COUPON003",
        "title": "满减优惠券",
        "description": "满50元减15元",
        "discountType": "AMOUNT",
        "discountValue": 15.0,
        "minOrderAmount": 50.0,
        "validFrom": "2024-01-01T00:00:00Z",
        "validTo": "2024-12-31T23:59:59Z",
        "storeCodes": ["VS001", "VS002", "VS003"],
        "usageLimit": 2,
        "status": "AVAILABLE",
        "imageUrl": "https://example.com/images/coupon3.jpg",
        "tags": ["满减", "高价值"]
    },
    {
        "couponId": "COUPON004",
        "title": "饮品专属券",
        "description": "购买任意饮品立减5元",
        "discountType": "AMOUNT",
        "discountValue": 5.0,
        "minOrderAmount": 15.0,
        "validFrom": "2024-03-01T00:00:00Z",
        "validTo": "2024-06-30T23:59:59Z",
        "storeCodes": ["VS001", "VS002", "VS004"],
        "usageLimit": 3,
        "status": "AVAILABLE",
        "imageUrl": "https://example.com/images/coupon4.jpg",
        "tags": ["饮品", "专属优惠"]
    },
    {
        "couponId": "COUPON005",
        "title": "汉堡套餐券",
        "description": "购买汉堡套餐享7.5折",
        "discountType": "PERCENTAGE",
        "discountValue": 25.0,  # 25% off
        "minOrderAmount": 40.0,
        "validFrom": "2024-04-01T00:00:00Z",
        "validTo": "2024-05-31T23:59:59Z",
        "storeCodes": ["VS001", "VS003", "VS005"],
        "usageLimit": 2,
        "status": "EXPIRED",  # 已过期，演示用
        "imageUrl": "https://example.com/images/coupon5.jpg",
        "tags": ["套餐", "限时"]
    }
]

def available_coupons(user_id: str = None, store_code: str = None) -> Dict[str, Any]:
    """
    查询用户当前可领取的优惠券列表
    
    参数:
      user_id: 用户ID（可选，虚拟MCP中可忽略）
      store_code: 门店代码（可选，筛选指定门店可用的优惠券）
    
    返回:
      符合 {success, data, error} 格式的结果
      其中data结构与麦当劳MCP的available_coupons对齐
    """
    try:
        # 过滤优惠券
        filtered_coupons = []
        
        for coupon in VIRTUAL_COUPONS:
            # 检查状态
            if coupon.get("status") != "AVAILABLE":
                continue
            
            # 检查门店限制
            if store_code:
                store_codes = coupon.get("storeCodes", [])
                if store_codes and store_code not in store_codes:
                    continue
            
            # 检查有效期
            now = datetime.datetime.now(datetime.timezone.utc).isoformat()
            valid_from = coupon.get("validFrom")
            valid_to = coupon.get("validTo")
            
            if valid_from and now < valid_from:
                continue
            if valid_to and now > valid_to:
                continue
            
            filtered_coupons.append(coupon)
        
        # 构建响应结构（对齐麦当劳MCP）
        result_data = {
            "coupons": filtered_coupons,
            "count": len(filtered_coupons),
            "userId": user_id,
            "storeCode": store_code,
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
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
            "error": f"查询优惠券时发生错误: {str(e)}"
        }

def _register_tools():
    """注册本模块的工具到MCP服务器"""
    from server import register_tool
    
    # available_coupons 工具的输入schema
    available_coupons_schema = {
        "type": "object",
        "properties": {
            "user_id": {
                "type": "string",
                "description": "用户ID（可选）"
            },
            "store_code": {
                "type": "string",
                "description": "门店代码（可选）"
            }
        }
    }
    
    register_tool(
        name="available_coupons",
        description="查询用户当前可领取的优惠券列表，返回券名称、图片、状态和促销标签",
        input_schema=available_coupons_schema
    )
    
    print("✓ 注册优惠券工具: available_coupons")

if __name__ == "__main__":
    # 测试代码
    print("测试 coupons.py 工具模块...")
    
    print("1. 测试 available_coupons (无参数):")
    result = available_coupons()
    print(f"成功: {result['success']}")
    if result["success"]:
        data = result["data"]
        print(f"优惠券数量: {data['count']}")
        for i, coupon in enumerate(data["coupons"][:3], 1):
            print(f"  {i}. {coupon['title']} - {coupon['description']}")
    
    print("\n2. 测试 available_coupons (指定门店 VS001):")
    result = available_coupons(store_code="VS001")
    print(f"成功: {result['success']}")
    if result["success"]:
        data = result["data"]
        print(f"优惠券数量: {data['count']}")
        for i, coupon in enumerate(data["coupons"], 1):
            print(f"  {i}. {coupon['title']}")
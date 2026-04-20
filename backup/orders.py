"""
订单相关工具模块
实现 create_order 和 query_order 工具，与麦当劳MCP接口对齐
使用内存存储订单状态（演示场景足够）
"""

import uuid
import datetime
from typing import Dict, Any, List, Optional

# 内存订单存储
orders_db = {}

# 订单状态枚举（与麦当劳MCP对齐）
ORDER_STATUS = {
    "PENDING": "pending",        # 待确认
    "CONFIRMED": "confirmed",    # 已确认
    "PREPARING": "preparing",    # 制作中
    "READY": "ready",            # 待取餐/配送
    "COMPLETED": "completed",    # 已完成
    "CANCELLED": "cancelled"     # 已取消
}

def generate_order_id() -> str:
    """生成订单ID"""
    return f"VS{str(uuid.uuid4())[:8].upper()}"

def create_order(
    store_code: str,
    user_id: str,
    items: List[Dict[str, Any]],
    coupon_ids: List[str] = None,
    delivery_address: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    创建新订单
    
    参数:
      store_code: 门店代码
      user_id: 用户ID
      items: 商品列表，每个商品包含 mealCode, quantity 等字段
      coupon_ids: 优惠券ID列表（可选）
      delivery_address: 配送地址（可选）
    
    返回:
      符合 {success, data, error} 格式的结果
      其中data结构与麦当劳MCP的create_order对齐
    """
    try:
        # 参数验证
        if not store_code:
            return {
                "success": False,
                "data": None,
                "error": "门店代码不能为空"
            }
        
        if not user_id:
            return {
                "success": False,
                "data": None,
                "error": "用户ID不能为空"
            }
        
        if not items or len(items) == 0:
            return {
                "success": False,
                "data": None,
                "error": "订单商品不能为空"
            }
        
        # 计算总价（简化版，实际应从菜单数据获取价格）
        total_amount = 0.0
        for item in items:
            quantity = item.get("quantity", 1)
            # 这里假设item中有price字段，实际可能需要查询菜单数据
            price = item.get("price", 20.0)  # 默认价格
            total_amount += price * quantity
        
        # 应用优惠券（简化）
        discount_amount = 0.0
        if coupon_ids and len(coupon_ids) > 0:
            discount_amount = total_amount * 0.1  # 假设优惠10%
        
        final_amount = total_amount - discount_amount
        
        # 生成订单ID和时间戳
        order_id = generate_order_id()
        now = datetime.datetime.now().isoformat() + "Z"
        
        # 创建订单对象
        order = {
            "orderId": order_id,
            "storeCode": store_code,
            "userId": user_id,
            "items": items,
            "totalAmount": round(total_amount, 2),
            "discountAmount": round(discount_amount, 2),
            "finalAmount": round(final_amount, 2),
            "status": ORDER_STATUS["PENDING"],
            "couponIds": coupon_ids or [],
            "deliveryAddress": delivery_address,
            "createdAt": now,
            "updatedAt": now,
            "estimatedReadyTime": "30分钟"  # 简化
        }
        
        # 保存到内存
        orders_db[order_id] = order
        
        # 构建响应结构（对齐麦当劳MCP）
        result_data = {
            "orderId": order_id,
            "storeCode": store_code,
            "totalAmount": order["totalAmount"],
            "finalAmount": order["finalAmount"],
            "status": order["status"],
            "createdAt": order["createdAt"],
            "estimatedReadyTime": order["estimatedReadyTime"]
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
            "error": f"创建订单时发生错误: {str(e)}"
        }

def query_order(order_id: str) -> Dict[str, Any]:
    """
    查询订单状态和详情
    
    参数:
      order_id: 订单ID
    
    返回:
      符合 {success, data, error} 格式的结果
      其中data结构与麦当劳MCP的query_order对齐
    """
    try:
        if not order_id:
            return {
                "success": False,
                "data": None,
                "error": "订单ID不能为空"
            }
        
        # 从内存查找订单
        order = orders_db.get(order_id)
        if not order:
            return {
                "success": False,
                "data": None,
                "error": f"未找到订单: {order_id}"
            }
        
        # 模拟订单状态流转（演示用）
        # 在实际系统中，状态应由业务逻辑更新
        current_status = order["status"]
        status_history = [
            {
                "status": ORDER_STATUS["PENDING"],
                "timestamp": order["createdAt"],
                "note": "订单已提交"
            }
        ]
        
        # 根据当前状态添加历史记录
        if current_status != ORDER_STATUS["PENDING"]:
            status_history.append({
                "status": ORDER_STATUS["CONFIRMED"],
                "timestamp": order["updatedAt"],
                "note": "订单已确认"
            })
        
        # 构建响应结构（对齐麦当劳MCP）
        result_data = {
            "orderId": order_id,
            "storeCode": order["storeCode"],
            "userId": order["userId"],
            "items": order["items"],
            "totalAmount": order["totalAmount"],
            "discountAmount": order["discountAmount"],
            "finalAmount": order["finalAmount"],
            "status": current_status,
            "statusHistory": status_history,
            "couponIds": order["couponIds"],
            "deliveryAddress": order.get("deliveryAddress"),
            "createdAt": order["createdAt"],
            "estimatedReadyTime": order["estimatedReadyTime"]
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
            "error": f"查询订单时发生错误: {str(e)}"
        }

def update_order_status(order_id: str, new_status: str) -> bool:
    """
    更新订单状态（内部函数）
    """
    if order_id not in orders_db:
        return False
    
    if new_status not in ORDER_STATUS.values():
        return False
    
    orders_db[order_id]["status"] = new_status
    orders_db[order_id]["updatedAt"] = datetime.datetime.now().isoformat() + "Z"
    return True

def _register_tools():
    """注册本模块的工具到MCP服务器"""
    from server import register_tool
    
    # create_order 工具的输入schema
    create_order_schema = {
        "type": "object",
        "properties": {
            "store_code": {
                "type": "string",
                "description": "门店代码"
            },
            "user_id": {
                "type": "string",
                "description": "用户ID"
            },
            "items": {
                "type": "array",
                "description": "商品列表",
                "items": {
                    "type": "object",
                    "properties": {
                        "mealCode": {"type": "string"},
                        "quantity": {"type": "integer", "default": 1},
                        "price": {"type": "number"}
                    },
                    "required": ["mealCode"]
                }
            },
            "coupon_ids": {
                "type": "array",
                "description": "优惠券ID列表",
                "items": {"type": "string"}
            },
            "delivery_address": {
                "type": "object",
                "description": "配送地址信息",
                "properties": {
                    "address": {"type": "string"},
                    "latitude": {"type": "number"},
                    "longitude": {"type": "number"},
                    "contactName": {"type": "string"},
                    "contactPhone": {"type": "string"}
                }
            }
        },
        "required": ["store_code", "user_id", "items"]
    }
    
    # query_order 工具的输入schema
    query_order_schema = {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "订单ID"
            }
        },
        "required": ["order_id"]
    }
    
    register_tool(
        name="create_order",
        description="创建新订单，返回订单ID和预计完成时间",
        input_schema=create_order_schema
    )
    
    register_tool(
        name="query_order",
        description="查询订单状态和详情，包括状态历史",
        input_schema=query_order_schema
    )
    
    print("✓ 注册订单工具: create_order, query_order")

if __name__ == "__main__":
    # 测试代码
    print("测试 orders.py 工具模块...")
    
    # 测试 create_order
    print("\n1. 测试 create_order:")
    test_items = [
        {"mealCode": "BG001", "quantity": 1, "price": 24.9},
        {"mealCode": "DR001", "quantity": 1, "price": 8.9}
    ]
    
    result = create_order(
        store_code="VS001",
        user_id="test_user_001",
        items=test_items,
        coupon_ids=["COUPON001"]
    )
    
    print(f"成功: {result['success']}")
    if result["success"]:
        data = result["data"]
        print(f"订单ID: {data['orderId']}")
        print(f"总金额: {data['totalAmount']}元")
        print(f"实付金额: {data['finalAmount']}元")
        print(f"状态: {data['status']}")
        
        # 测试 query_order
        print("\n2. 测试 query_order:")
        order_result = query_order(data["orderId"])
        print(f"成功: {order_result['success']}")
        if order_result["success"]:
            order_data = order_result["data"]
            print(f"商品数: {len(order_data['items'])}")
            print(f"状态历史: {len(order_data['statusHistory'])}条")
    else:
        print(f"错误: {result['error']}")
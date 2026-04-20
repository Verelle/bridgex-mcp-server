"""
订单相关工具模块 - 修正版 v2
修复内容：
  - takeWayCode 缺失时改为软兜底（默认 locker-in），不再直接返回 400
  - unit_price 从菜单读取（元），不再硬编码 2000
  - storeName 从 stores.json 读取，不再是 "虚拟快餐店"
  - totalAmount / realTotalAmount 去掉 /100
  - productName 从菜单读取
"""

import uuid
import datetime
import json
import os
import sys
from typing import Dict, Any, List, Optional

# 路径设置
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
STORES_FILE = os.path.join(DATA_DIR, "stores.json")
TOOLS_DIR = os.path.join(BASE_DIR, "tools")

# 将 tools 目录加入路径，以便 import pricing_corrected
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)
from pricing_corrected import find_meal_price, find_meal_name

# 内存订单存储
orders_db = {}

# 订单状态枚举
ORDER_STATUS = {
    "PENDING": "待支付",
    "PAID": "已支付",
    "PREPARING": "制作中",
    "READY": "待取餐",
    "COMPLETED": "已完成",
    "CANCELLED": "已取消"
}


def find_store_name(store_code: str) -> str:
    """根据门店编码从 stores.json 查找门店名称"""
    try:
        with open(STORES_FILE, 'r', encoding='utf-8') as f:
            stores = json.load(f)
        for store in stores:
            if store.get("storeCode") == store_code:
                return store.get("storeName", f"星选汉堡({store_code})")
    except Exception:
        pass
    return f"星选汉堡({store_code})"


def generate_order_id() -> str:
    """生成订单ID"""
    return f"VS{datetime.datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4())[:8].upper()}"


def generate_pay_id() -> str:
    """生成支付ID"""
    return str(uuid.uuid4()).replace("-", "")


def create_order(
    storeCode: str = None,
    beCode: str = None,
    addressId: str = None,
    takeWayCode: str = None,
    orderType: int = 1,
    items: List[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    创建订单 - 修正版 v2

    参数:
      storeCode: 门店编码
      beCode: BE编码
      addressId: 外送场景下必填
      takeWayCode: 到店取餐方式编码（可选，默认 locker-in 自取）
      orderType: 必填，到店：orderType=1，外送：orderType=2
      items: 商品列表（数组）

    返回:
      符合麦当劳MCP统一返回格式的结果
    """
    try:
        # 参数验证
        if orderType not in [1, 2]:
            return {
                "success": False,
                "code": 400,
                "message": "orderType参数错误，必须为1或2",
                "datetime": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "traceId": str(uuid.uuid4()),
                "data": None
            }

        if orderType == 2 and not addressId:
            return {
                "success": False,
                "code": 400,
                "message": "外送场景下addressId参数必填",
                "datetime": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "traceId": str(uuid.uuid4()),
                "data": None
            }

        # 到店场景：takeWayCode 缺失时软兜底，不报错
        if orderType == 1 and not takeWayCode:
            takeWayCode = "locker-in"

        if not items or len(items) == 0:
            return {
                "success": False,
                "code": 400,
                "message": "items参数不能为空",
                "datetime": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "traceId": str(uuid.uuid4()),
                "data": None
            }

        for i, item in enumerate(items):
            if "productCode" not in item:
                return {
                    "success": False,
                    "code": 400,
                    "message": f"items[{i}]缺少productCode字段",
                    "datetime": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "traceId": str(uuid.uuid4()),
                    "data": None
                }
            if "quantity" not in item:
                return {
                    "success": False,
                    "code": 400,
                    "message": f"items[{i}]缺少quantity字段",
                    "datetime": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "traceId": str(uuid.uuid4()),
                    "data": None
                }

        # 生成订单信息
        order_id = generate_order_id()
        pay_id = generate_pay_id()
        now = datetime.datetime.now()

        # 构建订单商品列表，从菜单读取价格和名称（单位：元）
        order_product_list = []
        total_amount = 0.0

        for item in items:
            product_code = item["productCode"]
            quantity = item["quantity"]

            unit_price = find_meal_price(product_code, storeCode)   # 元
            price = unit_price * quantity

            order_product_list.append({
                "productName": find_meal_name(product_code, storeCode),
                "quantity": quantity,
                "price": f"{price:.2f}",
                "comboItemList": [
                    {"itemName": find_meal_name(product_code, storeCode), "itemQuantity": quantity}
                ]
            })
            total_amount += price

        # 配送信息
        delivery_info = {
            "deliveryType": "立即送出",
            "deliveryAddress": "虚拟配送地址",
            "addressDetail": "xxx号房间",
            "customerNickname": "虚拟用户",
            "mobilePhone": "138****8888",
            "expectDeliveryTime": f"{now.hour + 1}:00"
        }

        # 门店名称从 stores.json 读取
        store_name = find_store_name(storeCode) if storeCode else "星选汉堡"

        # 创建订单对象
        order = {
            "orderId": order_id,
            "orderStatus": ORDER_STATUS["PENDING"],
            "storeName": store_name,
            "storeAddress": "上海市",
            "orderProductList": order_product_list,
            "totalAmount": f"{total_amount:.2f}",
            "realTotalAmount": f"{total_amount:.2f}",
            "totalDiscountAmount": "0.00",
            "couponList": [],
            "deliveryInfo": delivery_info,
            "createTime": now.strftime("%Y-%m-%d %H:%M:%S"),
            "deliveryPrice": "6.00" if orderType == 2 else "0.00",
            "realDeliveryPrice": "6.00" if orderType == 2 else "0.00",
            "productPrice": f"{total_amount:.2f}",
            "takeWay": takeWayCode if orderType == 1 else "",
            "pickupCode": "",
            "lockerCode": "",
            "mealAssistance": {
                "code": "",
                "name": "",
                "items": [{"name": ""}]
            }
        }

        orders_db[order_id] = order

        response = {
            "success": True,
            "code": 200,
            "message": "请求成功",
            "datetime": now.strftime("%Y-%m-%d %H:%M:%S"),
            "traceId": str(uuid.uuid4()),
            "data": {
                "orderId": order_id,
                "payId": pay_id,
                "payH5Url": f"https://star-select-burger.com/pay?orderId={order_id}&payId={pay_id}",
                "orderDetail": order
            }
        }

        return response

    except Exception as e:
        return {
            "success": False,
            "code": 500,
            "message": f"创建订单时发生错误: {str(e)}",
            "datetime": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "traceId": str(uuid.uuid4()),
            "data": None
        }


def query_order(orderId: str) -> Dict[str, Any]:
    """
    查询订单详情

    参数:
      orderId: 订单号，必填

    返回:
      符合麦当劳MCP统一返回格式的结果
    """
    try:
        if not orderId:
            return {
                "success": False,
                "code": 400,
                "message": "orderId参数必填",
                "datetime": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "traceId": str(uuid.uuid4()),
                "data": None
            }

        order = orders_db.get(orderId)
        if not order:
            return {
                "success": False,
                "code": 404,
                "message": f"未找到订单 '{orderId}'",
                "datetime": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "traceId": str(uuid.uuid4()),
                "data": None
            }

        return {
            "success": True,
            "code": 200,
            "message": "请求成功",
            "datetime": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "traceId": str(uuid.uuid4()),
            "data": order
        }

    except Exception as e:
        return {
            "success": False,
            "code": 500,
            "message": f"查询订单时发生错误: {str(e)}",
            "datetime": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "traceId": str(uuid.uuid4()),
            "data": None
        }


def _register_tools(register_tool_func):
    """注册本模块的工具到MCP服务器"""

    create_order_schema = {
        "type": "object",
        "properties": {
            "storeCode": {"type": "string", "description": "门店编码"},
            "beCode": {"type": "string", "description": "BE编码"},
            "addressId": {"type": "string", "description": "外送场景下必填"},
            "takeWayCode": {"type": "string", "description": "取餐方式编码，从 calculate-price 的 takeWayList 中获取"},
            "orderType": {
                "type": "number",
                "description": "必填，到店：orderType=1，外送：orderType=2",
                "default": 1,
                "enum": [1, 2]
            },
            "items": {
                "type": "array",
                "description": "商品列表（数组）",
                "items": {
                    "type": "object",
                    "properties": {
                        "productCode": {"type": "string", "description": "餐品编码，必填"},
                        "quantity": {"type": "number", "description": "商品数量，必填"},
                        "couponId": {"type": "string", "description": "优惠券ID"},
                        "couponCode": {"type": "string", "description": "优惠券编码"}
                    },
                    "required": ["productCode", "quantity"]
                }
            }
        },
        "required": ["orderType", "items"]
    }

    query_order_schema = {
        "type": "object",
        "properties": {
            "orderId": {"type": "string", "description": "订单号，必填"}
        },
        "required": ["orderId"]
    }

    register_tool_func(
        name="create-order",
        description="创建订单。当用户希望下单/购买选中商品时可以使用该工具进行下单。",
        input_schema=create_order_schema,
        handler=create_order
    )

    register_tool_func(
        name="query-order",
        description="查询订单详情。当用户希望查询订单状态、订单进度等信息时，可以使用该工具获取。",
        input_schema=query_order_schema,
        handler=query_order
    )

    print("[OK] 注册订单工具: create-order, query-order")


if __name__ == "__main__":
    print("测试 orders_corrected.py v2\n")

    print("1. 测试 create-order（到店，不传 takeWayCode）:")
    result = create_order(
        storeCode="SX001",
        orderType=1,
        items=[{"productCode": "SX_BG001", "quantity": 1}]
    )
    print(f"  成功: {result['success']}  ← 应为 True（不再因缺少takeWayCode报400）")
    if result["success"]:
        d = result["data"]["orderDetail"]
        print(f"  storeName: {d['storeName']}  ← 应含'星选汉堡'")
        print(f"  totalAmount: {d['totalAmount']}  ← 应为 22.90")
        order_id = result["data"]["orderId"]

    print("\n2. 测试 query-order:")
    if result["success"]:
        q = query_order(orderId=order_id)
        print(f"  成功: {q['success']}")
        if q["success"]:
            print(f"  订单状态: {q['data']['orderStatus']}")
            print(f"  订单金额: {q['data']['totalAmount']}元")

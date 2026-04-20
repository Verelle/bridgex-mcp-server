"""
菜单相关工具模块
实现 query_meals 和 query_meal_detail 工具，与麦当劳MCP接口对齐
"""

import json
import os
from typing import Dict, Any, List, Optional

# 项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
MENU_FILE = os.path.join(DATA_DIR, "menu.json")

def load_menu_data() -> List[Dict[str, Any]]:
    """加载菜单数据"""
    try:
        with open(MENU_FILE, 'r', encoding='utf-8') as f:
            menu_data = json.load(f)
        return menu_data
    except FileNotFoundError:
        print(f"警告: 菜单数据文件未找到: {MENU_FILE}")
        return []
    except json.JSONDecodeError as e:
        print(f"错误: 菜单数据文件格式错误: {e}")
        return []

def find_store_menu(store_code: str) -> Optional[Dict[str, Any]]:
    """根据门店代码查找菜单"""
    menu_data = load_menu_data()
    for store_menu in menu_data:
        if store_menu.get("storeCode") == store_code:
            return store_menu
    return None

def query_meals(store_code: str) -> Dict[str, Any]:
    """
    查询指定门店的菜单
    
    参数:
      store_code: 门店代码
    
    返回:
      符合 {success, data, error} 格式的结果
      其中data结构与麦当劳MCP的query_meals对齐
    """
    try:
        if not store_code:
            return {
                "success": False,
                "data": None,
                "error": "门店代码不能为空"
            }
        
        store_menu = find_store_menu(store_code)
        if not store_menu:
            return {
                "success": False,
                "data": None,
                "error": f"未找到门店 '{store_code}' 的菜单"
            }
        
        # 构建响应结构（对齐麦当劳MCP）
        result_data = {
            "storeCode": store_code,
            "categories": store_menu.get("categories", []),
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
            "error": f"查询菜单时发生错误: {str(e)}"
        }

def query_meal_detail(meal_code: str, store_code: str = None) -> Dict[str, Any]:
    """
    查询餐品详细信息
    
    参数:
      meal_code: 餐品代码
      store_code: 门店代码（可选）
    
    返回:
      符合 {success, data, error} 格式的结果
      其中data结构与麦当劳MCP的query_meal_detail对齐
    """
    try:
        if not meal_code:
            return {
                "success": False,
                "data": None,
                "error": "餐品代码不能为空"
            }
        
        menu_data = load_menu_data()
        found_meal = None
        found_store = None
        
        # 搜索餐品
        for store_menu in menu_data:
            store_code_current = store_menu.get("storeCode")
            
            # 如果指定了门店代码，只搜索该门店
            if store_code and store_code != store_code_current:
                continue
            
            for category in store_menu.get("categories", []):
                for item in category.get("items", []):
                    if item.get("mealCode") == meal_code:
                        found_meal = item
                        found_store = store_code_current
                        break
                if found_meal:
                    break
            if found_meal:
                break
        
        if not found_meal:
            error_msg = f"未找到餐品 '{meal_code}'"
            if store_code:
                error_msg += f"（门店: {store_code}）"
            return {
                "success": False,
                "data": None,
                "error": error_msg
            }
        
        # 构建响应结构（对齐麦当劳MCP）
        result_data = {
            "mealCode": meal_code,
            "mealName": found_meal.get("mealName", ""),
            "description": found_meal.get("description", ""),
            "price": found_meal.get("price", 0),
            "originalPrice": found_meal.get("originalPrice", 0),
            "available": found_meal.get("available", False),
            "imageUrl": found_meal.get("imageUrl", ""),
            "storeCode": found_store,
            "tags": found_meal.get("tags", []),
            "nutrition": {
                "calories": "450 kcal",
                "protein": "25 g",
                "fat": "20 g",
                "carbohydrate": "45 g"
            },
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
            "error": f"查询餐品详情时发生错误: {str(e)}"
        }

def _register_tools():
    """注册本模块的工具到MCP服务器"""
    from server import register_tool
    
    # query_meals 工具的输入schema
    query_meals_schema = {
        "type": "object",
        "properties": {
            "store_code": {
                "type": "string",
                "description": "门店代码"
            }
        },
        "required": ["store_code"]
    }
    
    # query_meal_detail 工具的输入schema
    query_meal_detail_schema = {
        "type": "object",
        "properties": {
            "meal_code": {
                "type": "string",
                "description": "餐品代码"
            },
            "store_code": {
                "type": "string",
                "description": "门店代码（可选）"
            }
        },
        "required": ["meal_code"]
    }
    
    register_tool(
        name="query_meals",
        description="查询指定门店的菜单，返回餐品分类和列表",
        input_schema=query_meals_schema
    )
    
    register_tool(
        name="query_meal_detail",
        description="查询餐品的详细信息，包括价格、营养成分等",
        input_schema=query_meal_detail_schema
    )
    
    print("✓ 注册菜单工具: query_meals, query_meal_detail")

if __name__ == "__main__":
    # 测试代码
    print("测试 menu.py 工具模块...")
    
    # 测试 query_meals
    print("\n1. 测试 query_meals (VS001):")
    result = query_meals("VS001")
    print(f"成功: {result['success']}")
    if result["success"]:
        data = result["data"]
        print(f"门店: {data['storeCode']}")
        print(f"分类数: {len(data['categories'])}")
    else:
        print(f"错误: {result['error']}")
    
    # 测试 query_meal_detail
    print("\n2. 测试 query_meal_detail (BG001):")
    result = query_meal_detail("BG001")
    print(f"成功: {result['success']}")
    if result["success"]:
        data = result["data"]
        print(f"餐品: {data['mealName']}")
        print(f"价格: {data['price']}元")
    else:
        print(f"错误: {result['error']}")
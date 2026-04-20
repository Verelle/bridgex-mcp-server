"""
门店相关工具模块
实现 query_nearby_stores 等工具，与麦当劳MCP接口对齐
"""

import json
import math
from typing import Dict, Any, List, Optional
import os

# 项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
STORES_FILE = os.path.join(DATA_DIR, "stores.json")

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    计算两个经纬度坐标之间的距离（公里）
    使用haversine公式
    """
    # 将角度转换为弧度
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    # 地球半径（公里）
    R = 6371.0
    
    # haversine公式
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = R * c
    return distance

def load_stores() -> List[Dict[str, Any]]:
    """加载门店数据"""
    try:
        with open(STORES_FILE, 'r', encoding='utf-8') as f:
            stores = json.load(f)
        return stores
    except FileNotFoundError:
        print(f"警告: 门店数据文件未找到: {STORES_FILE}")
        return []
    except json.JSONDecodeError as e:
        print(f"错误: 门店数据文件格式错误: {e}")
        return []

def query_nearby_stores(latitude: float, longitude: float, radius_km: float = 5.0) -> Dict[str, Any]:
    """
    查询附近门店
    
    参数:
      latitude: 纬度
      longitude: 经度
      radius_km: 搜索半径（公里），默认5公里
    
    返回:
      符合 {success, data, error} 格式的结果
      其中data结构与麦当劳MCP的query_nearby_stores对齐
    """
    try:
        # 参数验证
        if not (-90 <= latitude <= 90):
            return {
                "success": False,
                "data": None,
                "error": f"纬度必须在-90到90之间，当前值: {latitude}"
            }
        
        if not (-180 <= longitude <= 180):
            return {
                "success": False,
                "data": None,
                "error": f"经度必须在-180到180之间，当前值: {longitude}"
            }
        
        if radius_km <= 0:
            return {
                "success": False,
                "data": None,
                "error": f"搜索半径必须大于0，当前值: {radius_km}"
            }
        
        # 加载门店数据
        stores = load_stores()
        if not stores:
            return {
                "success": False,
                "data": None,
                "error": "门店数据加载失败"
            }
        
        # 计算距离并筛选
        nearby_stores = []
        for store in stores:
            store_lat = store.get("latitude")
            store_lon = store.get("longitude")
            
            if store_lat is None or store_lon is None:
                continue
            
            distance = haversine_distance(latitude, longitude, store_lat, store_lon)
            
            # 更新门店的距离信息
            store_with_distance = store.copy()
            store_with_distance["distanceKm"] = round(distance, 2)
            
            # 按距离排序
            store_with_distance["_distance"] = distance
            
            if distance <= radius_km:
                nearby_stores.append(store_with_distance)
        
        # 按距离排序
        nearby_stores.sort(key=lambda x: x["_distance"])
        
        # 移除临时字段
        for store in nearby_stores:
            store.pop("_distance", None)
        
        # 构建响应结构（对齐麦当劳MCP）
        result_data = {
            "stores": nearby_stores,
            "count": len(nearby_stores),
            "center": {
                "latitude": latitude,
                "longitude": longitude
            },
            "radiusKm": radius_km,
            "timestamp": "2024-01-01T00:00:00Z"  # 可以替换为实际时间戳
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
            "error": f"查询附近门店时发生错误: {str(e)}"
        }

def _register_tools(register_tool_func):
    """注册本模块的工具到MCP服务器"""
    # register_tool_func 参数由服务器传入
    
    # query_nearby_stores 工具的输入schema
    # 与麦当劳MCP的query_nearby_stores参数保持一致
    query_nearby_stores_schema = {
        "type": "object",
        "properties": {
            "latitude": {
                "type": "number",
                "description": "纬度，范围：-90 到 90",
                "minimum": -90,
                "maximum": 90
            },
            "longitude": {
                "type": "number", 
                "description": "经度，范围：-180 到 180",
                "minimum": -180,
                "maximum": 180
            },
            "radius_km": {
                "type": "number",
                "description": "搜索半径（公里），默认5公里",
                "default": 5.0,
                "minimum": 0.1,
                "maximum": 50
            }
        },
        "required": ["latitude", "longitude"]
    }
    
    register_tool_func(
        name="query_nearby_stores",
        description="查询指定坐标附近的门店，返回门店列表及距离信息",
        input_schema=query_nearby_stores_schema,
        handler=query_nearby_stores
    )
    
    print("✓ 注册门店工具: query_nearby_stores")

# 模块导入时自动注册工具（可选）
# _register_tools()

if __name__ == "__main__":
    # 测试代码
    print("测试 query_nearby_stores 工具...")
    
    # 测试徐家汇坐标
    test_lat = 31.199179
    test_lon = 121.445923
    test_radius = 10.0
    
    result = query_nearby_stores(test_lat, test_lon, test_radius)
    
    print(f"测试坐标: ({test_lat}, {test_lon})")
    print(f"搜索半径: {test_radius}公里")
    print(f"成功: {result['success']}")
    
    if result["success"]:
        data = result["data"]
        print(f"找到门店数: {data['count']}")
        
        for i, store in enumerate(data["stores"][:3], 1):
            print(f"  {i}. {store['storeName']} - 距离: {store['distanceKm']}公里")
    else:
        print(f"错误: {result['error']}")
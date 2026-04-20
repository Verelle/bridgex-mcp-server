#!/usr/bin/env python3
"""
真实MCP包装函数修正示例
展示如何将现有函数修正为与麦当劳官方文档对齐
同时保持向后兼容
"""

import warnings
from typing import Dict, Any, List, Optional

# 示例：修正 query_nearby_stores 函数
def query_nearby_stores_corrected(
    # 旧参数（向后兼容）
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    # 新参数（麦当劳标准）
    searchType: int = 2,  # 1=收藏，2=位置搜索
    beType: int = 1,      # 1=到店
    city: Optional[str] = None,
    keyword: Optional[str] = None,
    # 其他参数
    radius_km: Optional[float] = None  # 旧参数，可选
) -> Dict[str, Any]:
    """
    查询附近门店 - 修正版（向后兼容）
    
    支持两种参数模式：
    1. 旧模式：latitude, longitude, radius_km
    2. 新模式：searchType, beType, city, keyword（麦当劳标准）
    
    优先使用新模式参数，如果提供了旧参数，自动转换
    """
    
    # 检查是否使用旧参数
    using_old_params = latitude is not None and longitude is not None
    
    if using_old_params:
        # 发出弃用警告
        warnings.warn(
            "使用旧参数(latitude, longitude)已弃用，请使用searchType, beType, city, keyword参数",
            DeprecationWarning,
            stacklevel=2
        )
        
        # 自动转换：将经纬度转换为城市和关键词
        # 这里简化处理，实际应根据经纬度反查地址
        if city is None:
            city = "上海市"  # 默认城市
        if keyword is None:
            keyword = f"坐标({latitude},{longitude})"
        
        print(f"⚠️  参数转换: ({latitude}, {longitude}) -> {city} {keyword}")
    
    # 参数验证
    if searchType not in [1, 2]:
        return {
            "success": False,
            "code": 400,
            "message": "searchType参数错误，必须为1或2",
            "datetime": "2026-04-16 19:30:00",
            "traceId": "demo-trace-id",
            "data": None
        }
    
    if searchType == 2:
        if not city:
            return {
                "success": False,
                "code": 400,
                "message": "searchType=2时city参数必填",
                "datetime": "2026-04-16 19:30:00",
                "traceId": "demo-trace-id",
                "data": None
            }
        if not keyword:
            return {
                "success": False,
                "code": 400,
                "message": "searchType=2时keyword参数必填",
                "datetime": "2026-04-16 19:30:00",
                "traceId": "demo-trace-id",
                "data": None
            }
    
    # 模拟调用麦当劳MCP
    print(f"调用 query-nearby-stores: searchType={searchType}, beType={beType}, city={city}, keyword={keyword}")
    
    # 返回麦当劳标准格式
    return {
        "success": True,
        "code": 200,
        "message": "请求成功",
        "datetime": "2026-04-16 19:30:45",
        "traceId": "demo-trace-id-123456",
        "data": [
            {
                "storeCode": "VS001",
                "storeName": "虚拟快餐店(徐家汇店)",
                "beCode": "",
                "address": "上海市徐汇区虹桥路1号",
                "distance": "1.5"
            }
        ]
    }

# 示例：修正 query_meals 函数
def query_meals_corrected(
    storeCode: str,          # 新参数名（麦当劳标准）
    store_code: Optional[str] = None,  # 旧参数名（向后兼容）
    beCode: Optional[str] = None,
    orderType: int = 1
) -> Dict[str, Any]:
    """
    查询门店菜单 - 修正版
    
    参数名标准化：storeCode（麦当劳标准）
    保持向后兼容：store_code参数自动转换
    """
    
    # 处理旧参数
    if store_code is not None and storeCode == "storeCode默认值":
        # 如果storeCode是默认值，但store_code有值，使用store_code
        storeCode = store_code
        warnings.warn(
            "使用store_code参数已弃用，请使用storeCode",
            DeprecationWarning,
            stacklevel=2
        )
    
    if orderType not in [1, 2]:
        return {
            "success": False,
            "code": 400,
            "message": "orderType参数错误，必须为1或2",
            "datetime": "2026-04-16 19:30:00",
            "traceId": "demo-trace-id",
            "data": None
        }
    
    print(f"调用 query-meals: storeCode={storeCode}, orderType={orderType}")
    
    # 返回麦当劳标准格式
    return {
        "success": True,
        "code": 200,
        "message": "请求成功",
        "datetime": "2026-04-16 19:30:45",
        "traceId": "demo-trace-id-123456",
        "data": {
            "categories": [
                {
                    "name": "经典汉堡",
                    "meals": [
                        {"code": "BG001", "tags": []},
                        {"code": "BG002", "tags": ["新品"]}
                    ],
                    "daypart": 8
                }
            ],
            "meals": {
                "BG001": {"name": "巨无霸汉堡", "currentPrice": "25.0"},
                "BG002": {"name": "双层吉士汉堡", "currentPrice": "22.0"}
            }
        }
    }

# 示例：Wrapper类修正
class McpClientCorrected:
    """修正后的MCP客户端包装类示例"""
    
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.token = token
    
    def call_tool(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """调用MCP工具（简化示例）"""
        print(f"调用MCP工具: {tool_name}, 参数: {params}")
        # 实际应发送HTTP请求到MCP Server
        return {"success": True, "code": 200, "message": "请求成功", "data": {}}
    
    def query_nearby_stores(
        self,
        searchType: int = 2,
        beType: int = 1,
        city: Optional[str] = None,
        keyword: Optional[str] = None,
        # 向后兼容参数
        latitude: Optional[float] = None,
        longitude: Optional[float] = None
    ) -> Dict[str, Any]:
        """修正版query_nearby_stores方法"""
        
        # 构建参数
        params = {"searchType": searchType, "beType": beType}
        
        # 处理参数转换
        if latitude is not None and longitude is not None:
            # 使用经纬度参数（向后兼容）
            if city is None:
                city = "自动转换城市"
            if keyword is None:
                keyword = f"坐标({latitude},{longitude})"
            warnings.warn("使用latitude/longitude参数已弃用", DeprecationWarning)
        
        if city:
            params["city"] = city
        if keyword:
            params["keyword"] = keyword
        
        return self.call_tool("query-nearby-stores", params)

# 测试函数
def test_corrected_functions():
    """测试修正后的函数"""
    print("=== 测试修正版函数 ===")
    
    print("\n1. 测试 query_nearby_stores_corrected (新参数):")
    result = query_nearby_stores_corrected(searchType=1, beType=1)
    print(f"结果: {result['success']}, 状态码: {result['code']}")
    
    print("\n2. 测试 query_nearby_stores_corrected (旧参数，自动转换):")
    result = query_nearby_stores_corrected(latitude=31.23, longitude=121.47)
    print(f"结果: {result['success']}, 状态码: {result['code']}")
    
    print("\n3. 测试 query_meals_corrected:")
    result = query_meals_corrected(storeCode="VS001", orderType=1)
    print(f"结果: {result['success']}, 状态码: {result['code']}")
    
    print("\n4. 测试 McpClientCorrected:")
    client = McpClientCorrected("https://mcp.example.com", "token")
    result = client.query_nearby_stores(searchType=2, city="上海", keyword="人民广场")
    print(f"结果: {result['success']}, 状态码: {result['code']}")

if __name__ == "__main__":
    test_corrected_functions()
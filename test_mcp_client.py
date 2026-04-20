#!/usr/bin/env python3
"""
测试客户端：用于测试虚拟门店MCP Server
模拟MCP Client的基本握手和工具调用
"""

import json
import requests
import uuid
import sys

class TestMcpClient:
    """简单的MCP测试客户端"""
    
    def __init__(self, server_url="http://localhost:8000"):
        self.server_url = server_url
        self.request_id = 0
    
    def _send_request(self, method, params=None):
        """发送JSON-RPC请求"""
        self.request_id += 1
        
        payload = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": method,
            "params": params or {}
        }
        
        try:
            response = requests.post(
                self.server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"请求失败: {e}")
            return None
    
    def handshake(self):
        """执行MCP握手流程"""
        print("=== 执行MCP握手 ===")
        
        # 1. initialize
        print("1. 发送initialize请求...")
        init_params = {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "test-mcp-client",
                "version": "1.0.0"
            }
        }
        init_result = self._send_request("initialize", init_params)
        if init_result and "result" in init_result:
            print(f"✅ initialize成功: {init_result['result'].get('serverInfo', {})}")
        else:
            print("❌ initialize失败")
            return False
        
        # 2. initialized (notification)
        print("2. 发送initialized通知...")
        initialized_result = self._send_request("initialized")
        if initialized_result:
            print("✅ initialized成功")
        
        # 3. tools/list
        print("3. 获取工具列表...")
        tools_result = self._send_request("tools/list")
        if tools_result and "result" in tools_result:
            tools = tools_result["result"].get("tools", [])
            print(f"✅ 获取到 {len(tools)} 个工具")
            for tool in tools:
                print(f"   - {tool['name']}: {tool['description'][:50]}...")
            return tools
        else:
            print("❌ 获取工具列表失败")
            return False
    
    def test_tool(self, tool_name, params):
        """测试特定工具"""
        print(f"\n=== 测试工具: {tool_name} ===")
        print(f"参数: {json.dumps(params, ensure_ascii=False, indent=2)}")
        
        result = self._send_request(tool_name, params)
        if result:
            if "result" in result:
                tool_result = result["result"]
                print(f"✅ 工具调用成功")
                print(f"状态: {tool_result.get('success', 'N/A')}")
                print(f"状态码: {tool_result.get('code', 'N/A')}")
                print(f"消息: {tool_result.get('message', 'N/A')}")
                
                # 显示部分数据
                data = tool_result.get("data")
                if data:
                    if isinstance(data, str) and len(data) > 200:
                        print(f"数据预览: {data[:200]}...")
                    else:
                        print(f"数据: {json.dumps(data, ensure_ascii=False, indent=2)[:500]}...")
                return tool_result
            elif "error" in result:
                print(f"❌ 工具调用失败: {result['error']}")
                return None
        else:
            print("❌ 请求失败")
            return None
    
    def test_full_flow(self):
        """测试完整的点餐流程"""
        print("\n" + "="*50)
        print("测试完整点餐流程")
        print("="*50)
        
        # 1. 查询附近门店
        print("\n1. 查询附近门店")
        stores_result = self.test_tool("query-nearby-stores", {
            "searchType": 1,
            "beType": 1
        })
        
        if not stores_result or not stores_result.get("success"):
            print("❌ 查询门店失败，终止流程")
            return False
        
        # 获取门店代码（假设第一个门店）
        stores_data = stores_result.get("data")
        if stores_data and len(stores_data) > 0:
            store_code = stores_data[0].get("storeCode", "VS001")
        else:
            store_code = "VS001"
        
        print(f"使用门店: {store_code}")
        
        # 2. 查询门店菜单
        print("\n2. 查询门店菜单")
        meals_result = self.test_tool("query-meals", {
            "storeCode": store_code,
            "orderType": 1
        })
        
        if not meals_result or not meals_result.get("success"):
            print("⚠️  查询菜单失败，跳过后续步骤")
            return True
        
        # 3. 查询餐品详情
        print("\n3. 查询餐品详情")
        meal_detail_result = self.test_tool("query-meal-detail", {
            "code": "BG001",
            "orderType": 1
        })
        
        # 4. 查询门店优惠券
        print("\n4. 查询门店优惠券")
        coupons_result = self.test_tool("query-store-coupons", {
            "storeCode": store_code,
            "orderType": 1
        })
        
        # 5. 计算价格
        print("\n5. 计算价格")
        price_result = self.test_tool("calculate-price", {
            "storeCode": store_code,
            "orderType": 1,
            "items": [
                {"productCode": "BG001", "quantity": 2},
                {"productCode": "FR001", "quantity": 1}
            ]
        })
        
        if not price_result or not price_result.get("success"):
            print("⚠️  价格计算失败，跳过订单创建")
            return True
        
        # 6. 创建订单
        print("\n6. 创建订单")
        order_result = self.test_tool("create-order", {
            "storeCode": store_code,
            "takeWayCode": "locker-in",
            "orderType": 1,
            "items": [
                {"productCode": "BG001", "quantity": 1}
            ]
        })
        
        if order_result and order_result.get("success"):
            order_data = order_result.get("data", {})
            order_id = order_data.get("orderId")
            
            # 7. 查询订单
            if order_id:
                print("\n7. 查询订单")
                self.test_tool("query-order", {
                    "orderId": order_id
                })
        
        # 8. 查询可领优惠券
        print("\n8. 查询可领优惠券")
        self.test_tool("available-coupons", {})
        
        # 9. 查询我的优惠券
        print("\n9. 查询我的优惠券")
        self.test_tool("query-my-coupons", {})
        
        print("\n" + "="*50)
        print("完整流程测试完成")
        print("="*50)
        
        return True

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="测试虚拟门店MCP Server")
    parser.add_argument("--url", default="http://localhost:8000", help="MCP服务器URL")
    parser.add_argument("--handshake", action="store_true", help="只执行握手")
    parser.add_argument("--tool", help="测试特定工具")
    parser.add_argument("--params", help="工具参数(JSON格式)")
    parser.add_argument("--flow", action="store_true", help="测试完整流程")
    
    args = parser.parse_args()
    
    client = TestMcpClient(args.url)
    
    # 检查服务器是否运行
    try:
        health_response = requests.get(f"{args.url}/health", timeout=5)
        if health_response.status_code == 200:
            print(f"✅ 服务器运行正常: {args.url}")
        else:
            print(f"⚠️  服务器健康检查失败: {health_response.status_code}")
    except:
        print(f"❌ 无法连接到服务器: {args.url}")
        print("请确保服务器正在运行: python server_corrected.py")
        return 1
    
    # 执行握手
    tools = client.handshake()
    if not tools:
        print("❌ 握手失败，终止测试")
        return 1
    
    if args.handshake:
        return 0
    
    # 测试特定工具
    if args.tool:
        params = {}
        if args.params:
            try:
                params = json.loads(args.params)
            except json.JSONDecodeError as e:
                print(f"[FAIL] 参数解析失败: {e}")
                return 1
        
        client.test_tool(args.tool, params)
        return 0
    
    # 测试完整流程
    if args.flow:
        client.test_full_flow()
        return 0
    
    # 默认测试几个关键工具
    print("\n" + "="*50)
    print("测试关键工具")
    print("="*50)
    
    # 测试几个核心工具
    test_cases = [
        ("query-nearby-stores", {"searchType": 1, "beType": 1}),
        ("query-meals", {"storeCode": "VS001", "orderType": 1}),
        ("calculate-price", {
            "storeCode": "VS001", 
            "orderType": 1,
            "items": [{"productCode": "BG001", "quantity": 1}]
        }),
        ("available-coupons", {})
    ]
    
    for tool_name, params in test_cases:
        client.test_tool(tool_name, params)
    
    print("\n[OK] 基础测试完成")
    print("\n使用 --flow 参数测试完整点餐流程")
    print("使用 --tool <工具名> --params '<JSON参数>' 测试特定工具")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
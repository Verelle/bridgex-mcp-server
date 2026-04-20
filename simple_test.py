#!/usr/bin/env python3
"""
简单测试虚拟门店MCP Server的启动状态
"""

import requests
import json
import sys

def test_server(url="http://localhost:8000"):
    """测试服务器状态"""
    print("测试虚拟门店MCP Server启动状态...")
    print(f"服务器URL: {url}")
    
    # 测试1: 健康检查
    print("\n1. 测试健康检查端点...")
    try:
        response = requests.get(f"{url}/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print(f"[OK] 健康检查通过")
            print(f"   状态: {health_data.get('status', 'N/A')}")
            print(f"   工具数量: {health_data.get('tools_registered', 'N/A')}")
            print(f"   流式支持: {health_data.get('streaming_support', 'N/A')}")
        else:
            print(f"[FAIL] 健康检查失败: {response.status_code}")
            print(f"   响应: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"[FAIL] 健康检查异常: {e}")
        return False
    
    # 测试2: 根端点
    print("\n2. 测试根端点...")
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            root_data = response.json()
            print(f"[OK] 根端点访问成功")
            print(f"   服务器名称: {root_data.get('name', 'N/A')}")
            print(f"   已注册工具: {len(root_data.get('tools', []))}")
        else:
            print(f"[FAIL] 根端点访问失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] 根端点访问异常: {e}")
        return False
    
    # 测试3: 协议信息
    print("\n3. 测试协议信息端点...")
    try:
        response = requests.get(f"{url}/protocol", timeout=5)
        if response.status_code == 200:
            protocol_data = response.json()
            print(f"[OK] 协议信息获取成功")
            print(f"   协议: {protocol_data.get('protocol', 'N/A')}")
            print(f"   流式HTTP支持: {protocol_data.get('streamable_http', 'N/A')}")
            print(f"   端点: {json.dumps(protocol_data.get('endpoints', {}), ensure_ascii=False)}")
        else:
            print(f"[FAIL] 协议信息获取失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] 协议信息获取异常: {e}")
        return False
    
    # 测试4: 简单工具调用
    print("\n4. 测试简单工具调用...")
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "query-nearby-stores",
        "params": {
            "searchType": 1,
            "beType": 1
        }
    }
    
    try:
        response = requests.post(
            url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            if "result" in result:
                tool_result = result["result"]
                print(f"[OK] 工具调用成功")
                print(f"   调用状态: {tool_result.get('success', 'N/A')}")
                print(f"   状态码: {tool_result.get('code', 'N/A')}")
                print(f"   消息: {tool_result.get('message', 'N/A')}")
            elif "error" in result:
                print(f"[FAIL] 工具调用返回错误: {result['error']}")
                return False
            else:
                print(f"[FAIL] 工具调用返回格式异常")
                return False
        else:
            print(f"[FAIL] 工具调用失败: {response.status_code}")
            print(f"   响应: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"[FAIL] 工具调用异常: {e}")
        return False
    
    print("\n" + "="*50)
    print("[OK] 所有测试通过！虚拟门店MCP Server正常运行")
    print("="*50)
    return True

def main():
    """主函数"""
    url = "http://localhost:8000"
    if len(sys.argv) > 1:
        url = sys.argv[1]
    
    success = test_server(url)
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
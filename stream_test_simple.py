#!/usr/bin/env python3
"""
简化版Streamable HTTP兼容性测试
"""

import json
import requests
import sys
import time

def test_streamable_http():
    """测试Streamable HTTP兼容性"""
    server_url = "http://localhost:8000"
    
    print("Streamable HTTP兼容性测试")
    print("=" * 60)
    
    # 1. 检查服务器健康状态
    print("1. 检查服务器健康状态...")
    try:
        health = requests.get(f"{server_url}/health", timeout=5)
        if health.status_code == 200:
            data = health.json()
            print(f"   [OK] 服务器健康")
            print(f"   协议: {data.get('protocol')}")
            print(f"   流式支持: {data.get('streaming_support')}")
            print(f"   工具数量: {data.get('tools_registered')}")
        else:
            print(f"   [FAIL] 健康检查失败: {health.status_code}")
            return False
    except Exception as e:
        print(f"   [FAIL] 健康检查异常: {e}")
        return False
    
    # 2. 测试标准JSON-RPC
    print("\n2. 测试标准JSON-RPC调用...")
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "query-nearby-stores",
        "params": {"searchType": 1, "beType": 1}
    }
    
    try:
        response = requests.post(server_url, json=payload, timeout=10)
        print(f"   状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            if "result" in result:
                tool_result = result["result"]
                print(f"   [OK] 标准JSON-RPC调用成功")
                print(f"   工具调用成功: {tool_result.get('success')}")
            else:
                print(f"   [FAIL] JSON-RPC响应格式错误")
                return False
        else:
            print(f"   [FAIL] 标准JSON-RPC调用失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"   [FAIL] 标准JSON-RPC调用异常: {e}")
        return False
    
    # 3. 测试/stream端点
    print("\n3. 测试/stream端点...")
    payload_stream = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": "query-nearby-stores",
            "arguments": {"searchType": 1, "beType": 1}
        }
    }
    
    try:
        response = requests.post(
            f"{server_url}/stream",
            json=payload_stream,
            timeout=15,
            stream=True
        )
        
        print(f"   状态码: {response.status_code}")
        headers = dict(response.headers)
        print(f"   响应头: {{'transfer-encoding': '{headers.get('transfer-encoding', 'N/A')}'}}")
        
        if response.status_code == 200:
            # 读取流式响应
            content = b""
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    content += chunk
            
            try:
                result = json.loads(content.decode('utf-8'))
                if "result" in result:
                    tool_result = result["result"]
                    print(f"   [OK] 流式端点调用成功")
                    print(f"   工具调用成功: {tool_result.get('success')}")
                    
                    # 检查是否为分块传输
                    if 'chunked' in headers.get('transfer-encoding', '').lower():
                        print(f"   [OK] 检测到分块传输编码")
                    else:
                        print(f"   [WARN] 未检测到分块传输编码")
                else:
                    print(f"   [FAIL] 流式响应格式错误")
                    return False
            except json.JSONDecodeError as e:
                print(f"   [FAIL] JSON解析失败: {e}")
                return False
        else:
            print(f"   [FAIL] 流式端点调用失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"   [FAIL] 流式端点调用异常: {e}")
        return False
    
    # 4. 测试分块传输编码
    print("\n4. 测试分块传输编码...")
    payload_chunked = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "query-meals",
            "arguments": {"storeCode": "VS001", "orderType": 1}
        }
    }
    
    try:
        response = requests.post(
            server_url,  # 标准端点
            json=payload_chunked,
            headers={
                "Content-Type": "application/json",
                "Transfer-Encoding": "chunked"
            },
            timeout=15,
            stream=True
        )
        
        print(f"   状态码: {response.status_code}")
        headers = dict(response.headers)
        transfer_encoding = headers.get('transfer-encoding', '')
        
        if response.status_code == 200:
            # 读取响应
            content = b""
            for chunk in response.iter_content(chunk_size=512):
                if chunk:
                    content += chunk
            
            try:
                result = json.loads(content.decode('utf-8'))
                print(f"   [OK] 分块传输调用成功")
                
                if 'chunked' in transfer_encoding.lower():
                    print(f"   [OK] 服务器返回分块传输编码")
                else:
                    print(f"   [WARN] 服务器未返回分块传输编码: {transfer_encoding}")
            except Exception as e:
                print(f"   [FAIL] 响应解析失败: {e}")
                return False
        else:
            print(f"   [FAIL] 分块传输调用失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"   [FAIL] 分块传输调用异常: {e}")
        return False
    
    # 5. 测试协议信息端点
    print("\n5. 测试协议信息端点...")
    try:
        response = requests.get(f"{server_url}/protocol", timeout=5)
        if response.status_code == 200:
            protocol_info = response.json()
            print(f"   [OK] 协议信息获取成功")
            print(f"   协议: {protocol_info.get('protocol')}")
            print(f"   流式支持: {protocol_info.get('streamable_http')}")
            print(f"   标准端点: {protocol_info.get('endpoints', {}).get('standard')}")
            print(f"   流式端点: {protocol_info.get('endpoints', {}).get('streaming')}")
        else:
            print(f"   [WARN] 协议信息获取失败: {response.status_code} (可能旧版本)")
    except Exception as e:
        print(f"   [WARN] 协议信息获取异常: {e}")
    
    print("\n" + "=" * 60)
    print("[OK] Streamable HTTP兼容性测试完成")
    print("=" * 60)
    return True

def main():
    success = test_streamable_http()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
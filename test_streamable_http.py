#!/usr/bin/env python3
"""
测试虚拟门店MCP Server的Streamable HTTP兼容性
验证服务器是否兼容真实麦当劳MCP的Streamable HTTP协议
"""

import json
import requests
import sys
import time

def test_standard_jsonrpc(server_url="http://localhost:8000"):
    """测试标准JSON-RPC 2.0接口"""
    print("=== 测试标准JSON-RPC 2.0接口 ===")
    
    # 测试健康检查
    try:
        health_response = requests.get(f"{server_url}/health", timeout=5)
        if health_response.status_code == 200:
            health_data = health_response.json()
            print(f"✅ 健康检查通过: {health_data}")
        else:
            print(f"❌ 健康检查失败: {health_response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")
        return False
    
    # 测试标准工具调用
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
            server_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 标准JSON-RPC调用成功")
            print(f"响应ID: {result.get('id')}")
            print(f"是否有错误: {'error' in result}")
            
            if 'result' in result:
                tool_result = result['result']
                print(f"工具调用成功: {tool_result.get('success')}")
                print(f"状态码: {tool_result.get('code')}")
            
            return True
        else:
            print(f"❌ 标准JSON-RPC调用失败: {response.status_code}")
            print(f"响应: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ 标准JSON-RPC调用异常: {e}")
        return False

def test_streamable_http(server_url="http://localhost:8000"):
    """测试Streamable HTTP接口"""
    print("\n=== 测试Streamable HTTP接口 ===")
    
    # 测试/stream端点
    payload = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": "query-nearby-stores",
            "arguments": {
                "searchType": 1,
                "beType": 1
            }
        }
    }
    
    try:
        response = requests.post(
            f"{server_url}/stream",
            json=payload,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            timeout=15,
            stream=True  # 启用流式响应
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        
        # 检查是否为分块传输
        transfer_encoding = response.headers.get('transfer-encoding', '')
        if 'chunked' in transfer_encoding.lower():
            print("✅ 检测到分块传输编码 (Transfer-Encoding: chunked)")
        else:
            print(f"⚠️  未检测到分块传输编码: {transfer_encoding}")
        
        if response.status_code == 200:
            # 读取流式响应
            print("正在读取流式响应...")
            start_time = time.time()
            
            # 对于流式响应，我们可以逐块读取
            content = b""
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    content += chunk
                    print(f"收到块: {len(chunk)} 字节")
            
            elapsed_time = time.time() - start_time
            print(f"响应接收完成，耗时: {elapsed_time:.2f}秒")
            print(f"总响应大小: {len(content)} 字节")
            
            # 解析JSON响应
            try:
                result = json.loads(content.decode('utf-8'))
                print(f"✅ Streamable HTTP调用成功")
                print(f"响应ID: {result.get('id')}")
                
                if 'result' in result:
                    tool_result = result['result']
                    print(f"工具调用成功: {tool_result.get('success')}")
                
                return True
            except json.JSONDecodeError as e:
                print(f"❌ JSON解析失败: {e}")
                print(f"响应内容: {content[:500]}")
                return False
        else:
            print(f"❌ Streamable HTTP调用失败: {response.status_code}")
            print(f"响应: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ Streamable HTTP调用异常: {e}")
        return False

def test_chunked_transfer_encoding(server_url="http://localhost:8000"):
    """测试分块传输编码"""
    print("\n=== 测试分块传输编码 ===")
    
    # 使用Transfer-Encoding: chunked头部调用标准端点
    payload = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "query-meals",
            "arguments": {
                "storeCode": "VS001",
                "orderType": 1
            }
        }
    }
    
    try:
        response = requests.post(
            server_url,  # 标准端点
            json=payload,
            headers={
                "Content-Type": "application/json",
                "Transfer-Encoding": "chunked"  # 告诉服务器我们想要流式响应
            },
            timeout=15,
            stream=True
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        
        transfer_encoding = response.headers.get('transfer-encoding', '')
        if 'chunked' in transfer_encoding.lower():
            print("✅ 服务器返回分块传输编码")
        else:
            print(f"⚠️  服务器未返回分块传输编码: {transfer_encoding}")
        
        if response.status_code == 200:
            # 读取响应
            content = b""
            for chunk in response.iter_content(chunk_size=512):
                if chunk:
                    content += chunk
            
            try:
                result = json.loads(content.decode('utf-8'))
                print(f"✅ 分块传输调用成功")
                return True
            except Exception as e:
                print(f"❌ 响应解析失败: {e}")
                return False
        else:
            print(f"❌ 分块传输调用失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 分块传输调用异常: {e}")
        return False

def test_protocol_info(server_url="http://localhost:8000"):
    """测试协议信息端点"""
    print("\n=== 测试协议信息 ===")
    
    try:
        response = requests.get(f"{server_url}/protocol", timeout=5)
        if response.status_code == 200:
            protocol_info = response.json()
            print(f"✅ 协议信息获取成功")
            print(f"协议: {protocol_info.get('protocol')}")
            print(f"流式HTTP支持: {protocol_info.get('streamable_http')}")
            print(f"传输编码: {protocol_info.get('transfer_encoding')}")
            return True
        else:
            print(f"❌ 协议信息获取失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 协议信息获取异常: {e}")
        return False

def main():
    """主测试函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="测试虚拟门店MCP Server的Streamable HTTP兼容性")
    parser.add_argument("--url", default="http://localhost:8000", help="MCP服务器URL")
    
    args = parser.parse_args()
    server_url = args.url
    
    print("测试虚拟门店MCP Server的Streamable HTTP兼容性")
    print(f"服务器URL: {server_url}")
    print("-" * 60)
    
    # 等待服务器启动
    print("等待服务器启动...")
    max_retries = 10
    for i in range(max_retries):
        try:
            response = requests.get(f"{server_url}/health", timeout=2)
            if response.status_code == 200:
                print(f"✅ 服务器已启动 (尝试 {i+1}/{max_retries})")
                break
        except:
            if i < max_retries - 1:
                print(f"等待服务器启动... (尝试 {i+1}/{max_retries})")
                time.sleep(1)
            else:
                print(f"❌ 服务器未启动，请先运行: python server_corrected.py")
                return 1
    
    # 执行测试
    tests = [
        ("标准JSON-RPC接口", test_standard_jsonrpc),
        ("Streamable HTTP接口", test_streamable_http),
        ("分块传输编码", test_chunked_transfer_encoding),
        ("协议信息", test_protocol_info),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        print(f"开始测试: {test_name}")
        print('='*60)
        
        try:
            success = test_func(server_url)
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ 测试执行异常: {e}")
            results.append((test_name, False))
    
    # 输出结果汇总
    print(f"\n{'='*60}")
    print("测试结果汇总")
    print('='*60)
    
    all_passed = True
    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name}: {status}")
        if not success:
            all_passed = False
    
    print(f"\n{'='*60}")
    if all_passed:
        print("✅ 所有测试通过！虚拟门店MCP Server兼容Streamable HTTP协议")
        return 0
    else:
        print("❌ 部分测试失败，需要检查服务器实现")
        return 1

if __name__ == "__main__":
    sys.exit(main())
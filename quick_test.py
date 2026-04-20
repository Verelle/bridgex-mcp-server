#!/usr/bin/env python3
"""
快速测试：验证工具注册是否成功
不启动HTTP服务器
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_tool_registration():
    """测试工具注册"""
    print("测试工具注册...")
    
    # 清空现有的工具注册表
    from server_new import tools_registry, import_and_register_tools, register_tool
    
    # 清除现有注册（如果有）
    tools_registry.clear()
    
    # 注册工具
    import_and_register_tools()
    
    # 检查注册的工具数量
    tool_count = len(tools_registry)
    print(f"注册的工具数量: {tool_count}")
    
    if tool_count == 0:
        print("[FAIL] 没有工具被注册")
        return False
    
    # 列出所有注册的工具
    print("已注册的工具:")
    for tool_name in sorted(tools_registry.keys()):
        tool_info = tools_registry[tool_name]
        print(f"  - {tool_name}: {tool_info['description'][:50]}...")
    
    # 检查关键工具是否已注册
    expected_tools = [
        "query-nearby-stores",
        "query-meals",
        "query-meal-detail",
        "calculate-price",
        "create-order",
        "query-order",
        "available-coupons",
        "query-store-coupons",
        "query-my-coupons",
        "auto-bind-coupons"
    ]
    
    missing_tools = []
    for expected in expected_tools:
        if expected not in tools_registry:
            missing_tools.append(expected)
    
    if missing_tools:
        print(f"[FAIL] 缺少以下工具: {missing_tools}")
        return False
    
    print("[OK] 所有预期工具均已注册")
    return True

def test_tool_schemas():
    """测试工具schema"""
    print("\n测试工具schema...")
    
    from server_new import tools_registry
    
    for tool_name, tool_info in tools_registry.items():
        schema = tool_info.get("inputSchema")
        if not schema:
            print(f"[FAIL] 工具 {tool_name} 缺少inputSchema")
            return False
        
        # 检查schema基本结构
        if "type" not in schema:
            print(f"[FAIL] 工具 {tool_name} 的schema缺少type字段")
            return False
        
        print(f"  - {tool_name}: schema类型={schema.get('type')}")
    
    print("[OK] 所有工具schema检查通过")
    return True

def main():
    """主函数"""
    print("虚拟门店MCP Server快速测试")
    print("=" * 50)
    
    try:
        # 测试1：工具注册
        if not test_tool_registration():
            return 1
        
        # 测试2：工具schema
        if not test_tool_schemas():
            return 1
        
        print("\n" + "=" * 50)
        print("[OK] 所有测试通过！")
        print("服务器已准备好，可以运行: python server_new.py")
        return 0
        
    except Exception as e:
        print(f"[FAIL] 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
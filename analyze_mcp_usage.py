#!/usr/bin/env python3
"""
分析项目中McpClient的使用情况
"""

import os
import re
import sys

PROJECT_DIR = "C:/Users/Vera/.openclaw/workspace/modelstudio-agent-starter"

# 要搜索的方法名
METHODS_TO_SEARCH = [
    "query_nearby_stores",
    "query_meals", 
    "query_meal_detail",
    "calculate_price",
    "create_order",
    "query_order",
    "available_coupons"
]

def find_python_files(directory):
    """查找所有Python文件"""
    python_files = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    return python_files

def analyze_file(filepath):
    """分析单个文件中的McpClient使用"""
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    results = {}
    
    # 检查是否导入McpClient
    if "McpClient" in content or "mcp_client" in content:
        # 搜索每个方法的使用
        for method in METHODS_TO_SEARCH:
            # 简单正则匹配方法调用
            pattern = rf'{method}\s*\(([^)]*)\)'
            matches = re.findall(pattern, content)
            
            if matches:
                results[method] = []
                for match in matches:
                    # 分析参数
                    params = match.strip()
                    results[method].append({
                        'params': params,
                        'line_preview': get_line_preview(content, method)
                    })
    
    return results

def get_line_preview(content, method):
    """获取包含方法调用的行预览"""
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if method in line:
            # 返回行号和行内容
            start = max(0, i-1)
            end = min(len(lines), i+2)
            context = lines[start:end]
            return f"Line {i+1}: " + " | ".join(context)
    return ""

def main():
    """主函数"""
    print("分析McpClient使用情况...")
    print(f"项目目录: {PROJECT_DIR}")
    
    if not os.path.exists(PROJECT_DIR):
        print(f"❌ 项目目录不存在: {PROJECT_DIR}")
        return
    
    python_files = find_python_files(PROJECT_DIR)
    print(f"找到 {len(python_files)} 个Python文件")
    
    all_results = {}
    files_with_usage = []
    
    for filepath in python_files:
        results = analyze_file(filepath)
        if results:
            files_with_usage.append(filepath)
            all_results[filepath] = results
    
    print(f"\n找到 {len(files_with_usage)} 个使用McpClient的文件:")
    
    for filepath in files_with_usage:
        print(f"\n📁 {os.path.relpath(filepath, PROJECT_DIR)}")
        results = all_results[filepath]
        
        for method, calls in results.items():
            print(f"  {method}: {len(calls)} 次调用")
            for i, call in enumerate(calls[:2]):  # 只显示前2个
                print(f"    Call {i+1}: {call['params'][:100]}...")
                print(f"    Context: {call['line_preview'][:150]}...")
            if len(calls) > 2:
                print(f"    ... 还有 {len(calls)-2} 次调用")
    
    # 汇总统计
    print("\n" + "="*50)
    print("调用统计汇总:")
    print("="*50)
    
    total_calls = 0
    method_stats = {method: 0 for method in METHODS_TO_SEARCH}
    
    for filepath, results in all_results.items():
        for method, calls in results.items():
            method_stats[method] = method_stats.get(method, 0) + len(calls)
            total_calls += len(calls)
    
    for method, count in sorted(method_stats.items(), key=lambda x: x[1], reverse=True):
        if count > 0:
            print(f"{method}: {count} 次调用")
    
    print(f"\n总调用次数: {total_calls}")
    
    # 建议
    print("\n" + "="*50)
    print("修改建议:")
    print("="*50)
    
    if total_calls == 0:
        print("⚠️  未找到McpClient调用，可能是:")
        print("  1. 项目使用其他方式调用MCP")
        print("  2. 搜索模式不匹配")
        print("  3. 项目结构不同")
    else:
        print("✅ 找到McpClient调用，建议采用向后兼容策略:")
        print("  1. 保留现有方法签名")
        print("  2. 添加新参数（带默认值）")
        print("  3. 内部转换参数格式")
        print("  4. 添加弃用警告（可选）")

if __name__ == "__main__":
    main()
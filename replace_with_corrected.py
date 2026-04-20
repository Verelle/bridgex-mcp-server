#!/usr/bin/env python3
"""
替换脚本：将修正版工具替换原版工具
执行前请确保已备份原版工具
"""

import os
import shutil
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKUP_DIR = os.path.join(BASE_DIR, "backup")
TOOLS_DIR = os.path.join(BASE_DIR, "tools")

# 需要替换的工具模块映射
TOOL_MODULES = {
    "stores.py": "stores_corrected.py",
    "menu.py": "menu_corrected.py", 
    "pricing.py": "pricing_corrected.py",
    "orders.py": "orders_corrected.py",
    "coupons.py": "coupons_corrected.py"
}

def backup_original_tools():
    """备份原版工具到backup目录"""
    print("=== 备份原版工具 ===")
    
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
    
    for original_file in TOOL_MODULES.keys():
        original_path = os.path.join(TOOLS_DIR, original_file)
        backup_path = os.path.join(BACKUP_DIR, original_file)
        
        if os.path.exists(original_path):
            shutil.copy2(original_path, backup_path)
            print(f"✅ 备份: {original_file} -> backup/{original_file}")
        else:
            print(f"⚠️  原文件不存在: {original_file}")

def replace_with_corrected():
    """用修正版工具替换原版工具"""
    print("\n=== 替换为修正版工具 ===")
    
    for original_file, corrected_file in TOOL_MODULES.items():
        original_path = os.path.join(TOOLS_DIR, original_file)
        corrected_path = os.path.join(TOOLS_DIR, corrected_file)
        
        if not os.path.exists(corrected_path):
            print(f"❌ 修正版文件不存在: {corrected_file}")
            continue
        
        # 备份原文件（如果存在）
        if os.path.exists(original_path):
            timestamp = os.path.getmtime(original_path)
            backup_name = f"{original_file}.bak.{int(timestamp)}"
            backup_path = os.path.join(BACKUP_DIR, backup_name)
            shutil.copy2(original_path, backup_path)
        
        # 复制修正版文件到原文件名
        shutil.copy2(corrected_path, original_path)
        print(f"✅ 替换: {corrected_file} -> {original_file}")
    
    print("\n=== 更新服务器使用修正版工具 ===")
    
    # 更新server_new.py中的导入语句
    server_file = os.path.join(BASE_DIR, "server_new.py")
    if os.path.exists(server_file):
        with open(server_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 替换导入语句（简单替换）
        updated_content = content
        for original_file, corrected_file in TOOL_MODULES.items():
            module_name = original_file.replace('.py', '')
            corrected_module_name = corrected_file.replace('.py', '')
            
            # 替换import语句
            import_pattern = f"from tools.{module_name} import"
            if import_pattern in content:
                updated_content = updated_content.replace(
                    f"from tools.{module_name} import",
                    f"from tools.{corrected_module_name} import"
                )
                print(f"✅ 更新导入: tools.{module_name} -> tools.{corrected_module_name}")
        
        # 写回文件
        with open(server_file, 'w', encoding='utf-8') as f:
            f.write(updated_content)
        print("✅ 更新server_new.py导入语句完成")
    
    # 或者，直接建议使用server_corrected.py
    print("\n=== 替代方案 ===")
    print("你也可以直接使用已集成的 server_corrected.py，它已经使用了所有修正版工具。")
    print("启动命令: python server_corrected.py")

def restore_from_backup():
    """从备份恢复原版工具"""
    print("=== 从备份恢复原版工具 ===")
    
    for original_file in TOOL_MODULES.keys():
        original_path = os.path.join(TOOLS_DIR, original_file)
        backup_path = os.path.join(BACKUP_DIR, original_file)
        
        if os.path.exists(backup_path):
            shutil.copy2(backup_path, original_path)
            print(f"✅ 恢复: backup/{original_file} -> {original_file}")
        else:
            print(f"⚠️  备份文件不存在: backup/{original_file}")

def list_tools_status():
    """列出工具状态"""
    print("=== 当前工具状态 ===")
    
    for original_file, corrected_file in TOOL_MODULES.items():
        original_path = os.path.join(TOOLS_DIR, original_file)
        corrected_path = os.path.join(TOOLS_DIR, corrected_file)
        
        original_exists = "✅" if os.path.exists(original_path) else "❌"
        corrected_exists = "✅" if os.path.exists(corrected_path) else "❌"
        
        print(f"{original_file}: {original_exists} | 修正版: {corrected_file}: {corrected_exists}")

def main():
    """主函数"""
    print("虚拟门店MCP工具替换脚本")
    print("=" * 50)
    
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python replace_with_corrected.py backup     # 备份原版工具")
        print("  python replace_with_corrected.py replace    # 替换为修正版")
        print("  python replace_with_corrected.py restore    # 恢复原版")
        print("  python replace_with_corrected.py status     # 查看状态")
        return
    
    command = sys.argv[1].lower()
    
    if command == "backup":
        backup_original_tools()
    elif command == "replace":
        confirm = input("确定要替换原版工具吗？(y/n): ")
        if confirm.lower() == 'y':
            replace_with_corrected()
        else:
            print("取消替换")
    elif command == "restore":
        restore_from_backup()
    elif command == "status":
        list_tools_status()
    else:
        print(f"未知命令: {command}")

if __name__ == "__main__":
    main()
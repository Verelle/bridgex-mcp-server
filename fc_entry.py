#!/usr/bin/env python3
"""
阿里云函数计算入口点
将HTTP请求转发到FastAPI应用
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from mangum import Mangum
    from server_corrected import app
    
    # 使用Mangum包装FastAPI应用
    handler = Mangum(app)
    
except ImportError as e:
    print(f"导入依赖失败: {e}")
    print("请安装依赖: pip install mangum fastapi uvicorn")
    sys.exit(1)

def fc_handler(event, context):
    """
    阿里云函数计算标准入口点
    
    参数:
      event: 事件对象，包含HTTP请求信息
      context: 上下文对象
    
    返回:
      HTTP响应字典
    """
    return handler(event, context)

# 本地测试用
if __name__ == "__main__":
    import uvicorn
    print("启动本地测试服务器...")
    print("MCP服务器运行在: http://localhost:9000")
    print("健康检查: http://localhost:9000/health")
    print("按Ctrl+C停止服务器")
    uvicorn.run(app, host="0.0.0.0", port=9000)
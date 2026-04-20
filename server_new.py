#!/usr/bin/env python3
"""
虚拟门店MCP Server - HTTP模式
基于FastAPI实现的JSON-RPC 2.0服务器，兼容MCP协议
简化版，避免循环导入
"""

import json
import logging
from typing import Dict, Any, Callable
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
import uvicorn

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(title="虚拟门店MCP Server", description="BridgeX项目虚拟门店MCP服务")

# 工具注册表：方法名 -> {"schema": ..., "handler": ...}
tools_registry = {}

def register_tool(name: str, description: str, input_schema: Dict[str, Any], handler: Callable):
    """注册工具到MCP服务器"""
    tools_registry[name] = {
        "name": name,
        "description": description,
        "inputSchema": input_schema,
        "handler": handler
    }
    logger.info(f"注册工具: {name}")

# 导入工具模块以注册工具
def import_and_register_tools():
    """导入所有工具模块并注册工具"""
    logger.info("导入工具模块...")
    
    # 导入门店工具
    try:
        from tools.stores import _register_tools as register_store_tools
        register_store_tools(register_tool)
        logger.info("[OK] 门店工具注册完成")
    except ImportError as e:
        logger.error(f"导入门店工具失败: {e}")
    
    # 导入菜单工具
    try:
        from tools.menu import _register_tools as register_menu_tools
        register_menu_tools(register_tool)
        logger.info("[OK] 菜单工具注册完成")
    except ImportError as e:
        logger.error(f"导入菜单工具失败: {e}")
    
    # 导入订单工具
    try:
        from tools.orders import _register_tools as register_order_tools
        register_order_tools(register_tool)
        logger.info("[OK] 订单工具注册完成")
    except ImportError as e:
        logger.error(f"导入订单工具失败: {e}")
    
    # 导入优惠券工具
    try:
        from tools.coupons import _register_tools as register_coupon_tools
        register_coupon_tools(register_tool)
        logger.info("[OK] 优惠券工具注册完成")
    except ImportError as e:
        logger.error(f"导入优惠券工具失败: {e}")
    
    # 导入价格计算工具
    try:
        from tools.pricing import _register_tools as register_pricing_tools
        register_pricing_tools(register_tool)
        logger.info("[OK] 价格计算工具注册完成")
    except ImportError as e:
        logger.error(f"导入价格计算工具失败: {e}")
    
    logger.info(f"共注册 {len(tools_registry)} 个工具")

@app.post("/")
async def handle_jsonrpc(request: Request):
    """处理JSON-RPC 2.0请求"""
    try:
        data = await request.json()
    except json.JSONDecodeError:
        return JSONResponse({
            "jsonrpc": "2.0",
            "error": {
                "code": -32700,
                "message": "Parse error: Invalid JSON"
            },
            "id": None
        }, status_code=400)
    
    # 验证JSON-RPC 2.0基本结构
    if data.get("jsonrpc") != "2.0":
        return JSONResponse({
            "jsonrpc": "2.0",
            "error": {
                "code": -32600,
                "message": "Invalid Request: jsonrpc must be exactly '2.0'"
            },
            "id": data.get("id")
        }, status_code=400)
    
    method = data.get("method")
    params = data.get("params", {})
    request_id = data.get("id")
    
    logger.info(f"收到请求: method={method}, id={request_id}")
    
    # 处理MCP标准方法
    if method == "initialize":
        return handle_initialize(request_id, params)
    elif method == "initialized":
        return handle_initialized(request_id, params)
    elif method == "tools/list":
        return handle_tools_list(request_id, params)
    elif method in tools_registry:
        return handle_tool_call(method, request_id, params)
    else:
        return JSONResponse({
            "jsonrpc": "2.0",
            "error": {
                "code": -32601,
                "message": f"Method not found: {method}"
            },
            "id": request_id
        }, status_code=404)

def handle_initialize(request_id, params):
    """处理initialize请求（MCP握手第一步）"""
    logger.info("处理initialize请求")
    
    response = {
        "jsonrpc": "2.0",
        "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {}
            },
            "serverInfo": {
                "name": "virtual-store-mcp-server",
                "version": "1.0.0"
            }
        },
        "id": request_id
    }
    
    return JSONResponse(response)

def handle_initialized(request_id, params):
    """处理initialized通知（MCP握手第二步）"""
    logger.info("收到initialized通知，握手完成")
    
    # 这是一个notification，不返回结果
    return JSONResponse({})

def handle_tools_list(request_id, params):
    """处理tools/list请求（MCP握手第三步）"""
    logger.info("处理tools/list请求")
    
    # 构建工具列表（不包含handler）
    tools_list = []
    for name, info in tools_registry.items():
        tools_list.append({
            "name": info["name"],
            "description": info["description"],
            "inputSchema": info["inputSchema"]
        })
    
    response = {
        "jsonrpc": "2.0",
        "result": {
            "tools": tools_list
        },
        "id": request_id
    }
    
    logger.info(f"返回工具列表，共{len(tools_list)}个工具")
    return JSONResponse(response)

def handle_tool_call(method: str, request_id, params: Dict[str, Any]):
    """处理工具调用请求"""
    logger.info(f"处理工具调用: {method}, params={params}")
    
    try:
        # 获取工具处理器
        tool_info = tools_registry.get(method)
        if not tool_info or "handler" not in tool_info:
            raise ValueError(f"工具未注册或缺少处理器: {method}")
        
        handler = tool_info["handler"]
        
        # 调用处理器
        result = handler(**params)
        
        # 统一返回格式
        response = {
            "jsonrpc": "2.0",
            "result": result,
            "id": request_id
        }
        
        logger.info(f"工具调用成功: {method}")
        return JSONResponse(response)
        
    except Exception as e:
        logger.error(f"工具调用失败: {method}, error={str(e)}")
        
        error_response = {
            "jsonrpc": "2.0",
            "error": {
                "code": -32000,
                "message": f"Tool execution error: {str(e)}",
                "data": {
                    "method": method,
                    "params": params
                }
            },
            "id": request_id
        }
        
        return JSONResponse(error_response, status_code=500)

def run_server(host: str = "0.0.0.0", port: int = 8000):
    """启动MCP服务器"""
    # 先注册工具
    import_and_register_tools()
    
    logger.info(f"启动虚拟门店MCP Server: http://{host}:{port}")
    logger.info(f"支持工具: {', '.join(tools_registry.keys())}")
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info"
    )

if __name__ == "__main__":
    run_server()
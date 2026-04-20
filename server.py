#!/usr/bin/env python3
"""
虚拟门店MCP Server - HTTP模式
基于FastAPI实现的JSON-RPC 2.0服务器，兼容MCP协议
"""

import json
import logging
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
import uvicorn

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(title="虚拟门店MCP Server", description="BridgeX项目虚拟门店MCP服务")

# 工具注册表
tools_registry = {}

def register_tool(name: str, description: str, input_schema: Dict[str, Any]):
    """注册工具到MCP服务器"""
    tools_registry[name] = {
        "name": name,
        "description": description,
        "inputSchema": input_schema
    }
    logger.info(f"注册工具: {name}")

# MCP工具实现导入
from tools.stores import query_nearby_stores
from tools.menu import query_meals, query_meal_detail
from tools.orders import create_order, query_order
from tools.coupons import available_coupons
from tools.pricing import calculate_price

# 注册核心工具（7个）
# 这些工具将在相应模块导入后自动注册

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
    
    logger.info(f"initialize响应: {json.dumps(response, indent=2)}")
    return JSONResponse(response)

def handle_initialized(request_id, params):
    """处理initialized通知（MCP握手第二步）"""
    logger.info("收到initialized通知，握手完成")
    
    # 这是一个notification，不返回结果
    return JSONResponse({})

def handle_tools_list(request_id, params):
    """处理tools/list请求（MCP握手第三步）"""
    logger.info("处理tools/list请求")
    
    # 确保工具已注册
    from tools.stores import _register_tools
    from tools.menu import _register_tools as _register_menu_tools
    from tools.orders import _register_tools as _register_order_tools
    from tools.coupons import _register_tools as _register_coupon_tools
    from tools.pricing import _register_tools as _register_pricing_tools
    
    # 调用各模块的注册函数
    _register_tools()
    _register_menu_tools()
    _register_order_tools()
    _register_coupon_tools()
    _register_pricing_tools()
    
    tools_list = list(tools_registry.values())
    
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
        # 根据方法名分发到具体工具函数
        if method == "query_nearby_stores":
            from tools.stores import query_nearby_stores
            result = query_nearby_stores(**params)
        elif method == "query_meals":
            from tools.menu import query_meals
            result = query_meals(**params)
        elif method == "query_meal_detail":
            from tools.menu import query_meal_detail
            result = query_meal_detail(**params)
        elif method == "available_coupons":
            from tools.coupons import available_coupons
            result = available_coupons(**params)
        elif method == "calculate_price":
            from tools.pricing import calculate_price
            result = calculate_price(**params)
        elif method == "create_order":
            from tools.orders import create_order
            result = create_order(**params)
        elif method == "query_order":
            from tools.orders import query_order
            result = query_order(**params)
        else:
            raise ValueError(f"未知工具: {method}")
        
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
    logger.info(f"启动虚拟门店MCP Server: http://{host}:{port}")
    logger.info(f"支持工具: {', '.join(tools_registry.keys())}")
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info"
    )

if __name__ == "__main__":
    # 导入工具模块以注册工具
    from tools.stores import _register_tools
    from tools.menu import _register_tools as _register_menu_tools
    from tools.orders import _register_tools as _register_order_tools
    from tools.coupons import _register_tools as _register_coupon_tools
    from tools.pricing import _register_tools as _register_pricing_tools
    
    _register_tools()
    _register_menu_tools()
    _register_order_tools()
    _register_coupon_tools()
    _register_pricing_tools()
    
    run_server()
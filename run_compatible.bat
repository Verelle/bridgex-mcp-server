@echo off
echo ========================================
echo 虚拟门店MCP Server (兼容版) 启动脚本
echo 兼容真实麦当劳MCP的Streamable HTTP协议
echo ========================================

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.7+
    pause
    exit /b 1
)

REM 检查依赖
echo 检查依赖包...
pip list | findstr fastapi >nul
if errorlevel 1 (
    echo 安装依赖包...
    pip install -r requirements.txt
) else (
    echo FastAPI已安装
)

REM 启动服务器
echo.
echo 启动虚拟门店MCP Server (兼容版)...
echo 标准JSON-RPC端点: http://localhost:8000/
echo 流式HTTP端点: http://localhost:8000/stream
echo 健康检查: http://localhost:8000/health
echo 协议信息: http://localhost:8000/protocol
echo.
echo 按Ctrl+C停止服务器
echo.

python server_corrected.py

if errorlevel 1 (
    echo.
    echo 使用uvicorn直接启动作为备选方案...
    uvicorn server_corrected:app --host 0.0.0.0 --port 8000 --reload
)

pause
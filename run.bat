@echo off
echo ========================================
echo 虚拟门店MCP Server启动脚本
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
    echo 安装FastAPI...
    pip install fastapi uvicorn
) else (
    echo FastAPI已安装
)

REM 启动服务器
echo.
echo 启动虚拟门店MCP Server...
echo 访问地址: http://localhost:8000
echo 按Ctrl+C停止服务器
echo.

python server.py

if errorlevel 1 (
    echo.
    echo 使用uvicorn启动作为备选方案...
    uvicorn server:app --host 0.0.0.0 --port 8000 --reload
)

pause
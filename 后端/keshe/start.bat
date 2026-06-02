@echo off
chcp 65001 >nul
echo ========================================
echo 智能校园门禁识别系统 - 后端启动
echo ========================================
echo.

echo [1/3] 检查虚拟环境...
if not exist ".venv" (
    echo  虚拟环境不存在，请先运行: python -m venv .venv
    pause
    exit /b 1
)

echo [2/3] 激活虚拟环境...
call .venv\Scripts\activate.bat

echo [3/3] 启动FastAPI服务...
echo.
echo ✅ 服务地址: http://localhost:8000
echo ✅ API文档: http://localhost:8000/docs
echo ✅ ReDoc文档: http://localhost:8000/redoc
echo.
echo 按 Ctrl+C 停止服务
echo ========================================
echo.

python main.py

pause

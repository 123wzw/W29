@echo off
echo ========================================
echo  十字路口交通流 3D 可视化 - 服务端
echo ========================================
echo.

echo [1/3] 检查 Python 环境...
python --version
if errorlevel 1 (
    echo 错误: 未找到 Python，请先安装 Python 3.7+
    pause
    exit /b 1
)

echo.
echo [2/3] 安装依赖...
pip install -r requirements.txt

echo.
echo [3/3] 启动 WebSocket 服务器...
echo.
echo 服务器已启动: ws://localhost:8765
echo 请在浏览器中打开 index.html 查看可视化界面
echo 按 Ctrl+C 停止服务器
echo.

python server.py

pause

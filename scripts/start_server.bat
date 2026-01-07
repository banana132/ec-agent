@echo off
REM POSPro库存管理Agent API服务启动脚本（Windows）

echo 正在启动POSPro库存管理Agent API服务...

REM 激活虚拟环境（如果存在）
if exist venv (
    echo 激活虚拟环境...
    call venv\Scripts\activate.bat
)

REM 检查配置文件
if not exist .env (
    echo 错误: .env文件不存在
    echo 请复制env-example.txt为.env并填写配置
    pause
    exit /b 1
)

REM 创建日志目录
if not exist logs mkdir logs

REM 启动服务
echo 启动服务在 http://0.0.0.0:8001
echo Web界面: http://localhost:8001
echo API文档: http://localhost:8001/docs
echo.
echo 按Ctrl+C停止服务
echo.

python -m src.api.main
pause


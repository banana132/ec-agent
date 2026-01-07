@echo off
chcp 65001 > nul

echo 正在重启POSPro库存管理Agent API服务...

REM 获取脚本所在目录
set SCRIPT_DIR=%~dp0

REM 停止服务
echo 第一步：停止现有服务
call "%SCRIPT_DIR%stop_server.bat"

REM 等待一会儿
timeout /t 2 /nobreak > nul

REM 启动服务
echo.
echo 第二步：启动服务
call "%SCRIPT_DIR%start_server.bat"


@echo off
chcp 65001 > nul

echo 检查POSPro库存管理Agent API服务状态...
echo.

REM 检查是否有uvicorn进程在运行
set FOUND=0
for /f "tokens=2" %%a in ('tasklist /FI "IMAGENAME eq python.exe" /FO LIST ^| findstr /C:"PID:"') do (
    wmic process where "ProcessId=%%a" get CommandLine 2>nul | findstr /C:"uvicorn" /C:"src.api.main" >nul
    if not errorlevel 1 (
        set FOUND=1
        echo ✅ 服务正在运行
        echo.
        echo 进程 ID: %%a
        goto :check_health
    )
)

if %FOUND%==0 (
    echo ❌ 服务未运行
    pause
    exit /b 1
)

:check_health
echo.
echo 服务健康检查:
curl -s http://127.0.0.1:8001/health 2>nul
if errorlevel 1 (
    echo ⚠️  无法连接到服务
) else (
    echo.
    echo ✅ 服务运行正常
)

echo.
echo 访问地址:
echo   - Web界面: http://127.0.0.1:8001
echo   - API文档: http://127.0.0.1:8001/docs
echo   - 健康检查: http://127.0.0.1:8001/health
echo.

pause


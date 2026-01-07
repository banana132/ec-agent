@echo off
chcp 65001 > nul

echo 正在停止POSPro库存管理Agent API服务...

REM 查找uvicorn进程
for /f "tokens=2" %%a in ('tasklist /FI "IMAGENAME eq python.exe" /FO LIST ^| findstr /C:"PID:"') do (
    REM 检查这个进程是否是uvicorn
    wmic process where "ProcessId=%%a" get CommandLine 2>nul | findstr /C:"uvicorn" /C:"src.api.main" >nul
    if not errorlevel 1 (
        echo 找到进程: %%a
        taskkill /PID %%a /F >nul 2>&1
        if not errorlevel 1 (
            echo 已停止进程 %%a
        )
    )
)

echo.
echo ✅ 服务已停止
pause


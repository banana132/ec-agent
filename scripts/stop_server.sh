#!/bin/bash

echo "正在停止POSPro库存管理Agent API服务..."

# 方法1：通过进程名查找uvicorn
PIDS=$(ps aux | grep -E "(uvicorn|src\.api\.main)" | grep -v grep | awk '{print $2}')

# 方法2：如果方法1没找到，尝试通过端口查找（需要端口号从.env读取）
if [ -z "$PIDS" ]; then
    # 默认端口8001
    PORT=8001
    
    # 尝试从.env读取端口
    if [ -f .env ]; then
        ENV_PORT=$(grep "^FASTAPI_PORT=" .env | cut -d'=' -f2 | tr -d ' ')
        if [ -n "$ENV_PORT" ]; then
            PORT=$ENV_PORT
        fi
    fi
    
    echo "通过端口 $PORT 查找服务进程..."
    PIDS=$(lsof -ti :$PORT 2>/dev/null)
fi

if [ -z "$PIDS" ]; then
    echo "❌ 没有找到运行中的服务"
    exit 1
fi

echo "找到以下进程: $PIDS"
echo ""

for PID in $PIDS; do
    echo "进程信息 (PID: $PID):"
    ps -p $PID -o pid,command 2>/dev/null
done

echo ""
echo "正在停止进程..."

for PID in $PIDS; do
    kill -15 $PID 2>/dev/null
    if [ $? -eq 0 ]; then
        echo "✓ 已发送停止信号到进程 $PID"
    fi
done

# 等待进程结束
sleep 2

# 检查是否还有进程在运行
REMAINING_PIDS=""
for PID in $PIDS; do
    if ps -p $PID > /dev/null 2>&1; then
        REMAINING_PIDS="$REMAINING_PIDS $PID"
    fi
done

if [ -z "$REMAINING_PIDS" ]; then
    echo "✅ 服务已成功停止"
else
    echo "⚠️  部分进程未响应，强制停止..."
    for PID in $REMAINING_PIDS; do
        kill -9 $PID 2>/dev/null
        if [ $? -eq 0 ]; then
            echo "✓ 已强制停止进程 $PID"
        fi
    done
    sleep 1
    echo "✅ 服务已强制停止"
fi


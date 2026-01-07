#!/bin/bash

echo "检查POSPro库存管理Agent API服务状态..."
echo ""

# 方法1：通过进程名查找
PIDS=$(ps aux | grep -E "(uvicorn|src\.api\.main)" | grep -v grep | awk '{print $2}')

# 方法2：如果方法1没找到，尝试通过端口查找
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
    
    PIDS=$(lsof -ti :$PORT 2>/dev/null)
fi

if [ -z "$PIDS" ]; then
    echo "❌ 服务未运行"
    echo ""
    echo "启动服务："
    echo "  ./scripts/start_server.sh"
    exit 1
fi

echo "✅ 服务正在运行"
echo ""
echo "进程信息:"
for PID in $PIDS; do
    ps -p $PID -o pid,ppid,user,time,command 2>/dev/null
done
echo ""

# 检查端口
PORT=8001
if [ -f .env ]; then
    ENV_PORT=$(grep "^FASTAPI_PORT=" .env | cut -d'=' -f2 | tr -d ' ')
    if [ -n "$ENV_PORT" ]; then
        PORT=$ENV_PORT
    fi
fi

PORT_INFO=$(lsof -i :$PORT -P -n 2>/dev/null | grep LISTEN | head -1)
if [ -n "$PORT_INFO" ]; then
    echo "端口状态:"
    echo "$PORT_INFO"
    echo ""
fi

# 检查服务健康状态
echo "服务健康检查:"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:$PORT/health)

if [ "$HTTP_CODE" = "200" ]; then
    echo "✅ 服务健康 (HTTP 200)"
    echo ""
    curl -s http://127.0.0.1:$PORT/health | python3 -m json.tool 2>/dev/null || curl -s http://127.0.0.1:$PORT/health
else
    echo "⚠️  服务响应异常 (HTTP $HTTP_CODE)"
fi

echo ""
echo "访问地址:"
echo "  - Web界面: http://127.0.0.1:$PORT"
echo "  - API文档: http://127.0.0.1:$PORT/docs"
echo "  - 健康检查: http://127.0.0.1:$PORT/health"


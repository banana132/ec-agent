#!/bin/bash

echo "正在重启POSPro库存管理Agent API服务..."

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 停止服务
echo "第一步：停止现有服务"
"$SCRIPT_DIR/stop_server.sh"

# 等待一会儿
sleep 2

# 启动服务
echo ""
echo "第二步：启动服务"
"$SCRIPT_DIR/start_server.sh"


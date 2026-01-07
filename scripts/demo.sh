#!/bin/bash

# 服务管理功能演示脚本

echo "╔════════════════════════════════════════════════════════╗"
echo "║  POSPro 智能库存管理 Agent - 服务管理功能演示        ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

echo "📍 当前目录: $(pwd)"
echo ""

# 演示1：检查当前状态
echo "═══════════════════════════════════════════════════════"
echo "演示 1️⃣ : 检查服务状态"
echo "═══════════════════════════════════════════════════════"
./scripts/status.sh 2>&1 || echo "（服务当前未运行）"
echo ""
read -p "按回车继续..." dummy

# 演示2：启动服务
echo ""
echo "═══════════════════════════════════════════════════════"
echo "演示 2️⃣ : 启动服务"
echo "═══════════════════════════════════════════════════════"
echo "执行: ./scripts/start_server.sh"
echo ""
echo "⏳ 服务将在后台启动，请稍候..."
./scripts/start_server.sh > /tmp/ec-assistant-start.log 2>&1 &
START_PID=$!

# 等待服务启动
echo "等待服务初始化..."
for i in {1..10}; do
    sleep 1
    if curl -s http://127.0.0.1:8001/health > /dev/null 2>&1; then
        echo "✅ 服务已成功启动！"
        break
    fi
    echo -n "."
done
echo ""
echo ""
read -p "按回车继续..." dummy

# 演示3：再次检查状态
echo ""
echo "═══════════════════════════════════════════════════════"
echo "演示 3️⃣ : 验证服务已启动"
echo "═══════════════════════════════════════════════════════"
./scripts/status.sh
echo ""
read -p "按回车继续..." dummy

# 演示4：测试API
echo ""
echo "═══════════════════════════════════════════════════════"
echo "演示 4️⃣ : 测试API健康检查"
echo "═══════════════════════════════════════════════════════"
echo "执行: curl http://127.0.0.1:8001/health"
echo ""
curl -s http://127.0.0.1:8001/health | python3 -m json.tool 2>/dev/null || curl -s http://127.0.0.1:8001/health
echo ""
echo ""
read -p "按回车继续..." dummy

# 演示5：停止服务
echo ""
echo "═══════════════════════════════════════════════════════"
echo "演示 5️⃣ : 停止服务"
echo "═══════════════════════════════════════════════════════"
./scripts/stop_server.sh
echo ""
read -p "按回车继续..." dummy

# 演示6：确认服务已停止
echo ""
echo "═══════════════════════════════════════════════════════"
echo "演示 6️⃣ : 确认服务已停止"
echo "═══════════════════════════════════════════════════════"
./scripts/status.sh 2>&1 || echo "✅ 确认服务已停止"
echo ""

# 总结
echo ""
echo "╔════════════════════════════════════════════════════════╗"
echo "║                     演示完成！                         ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""
echo "📚 可用的命令："
echo "  ./scripts/start_server.sh    - 启动服务"
echo "  ./scripts/stop_server.sh     - 停止服务"
echo "  ./scripts/status.sh          - 检查状态"
echo "  ./scripts/restart_server.sh  - 重启服务"
echo ""
echo "📖 文档："
echo "  README.md                    - 项目说明"
echo "  QUICK_START.md               - 快速开始"
echo "  docs/SERVER_MANAGEMENT.md    - 服务管理指南"
echo "  scripts/README.md            - 脚本说明"
echo ""
echo "🌐 服务地址（启动后）："
echo "  Web界面: http://127.0.0.1:8001"
echo "  API文档: http://127.0.0.1:8001/docs"
echo "  健康检查: http://127.0.0.1:8001/health"
echo ""
echo "感谢使用！🎉"


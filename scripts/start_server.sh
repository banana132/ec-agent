#!/bin/bash

# POSPro库存管理Agent API服务启动脚本

echo "正在启动POSPro库存管理Agent API服务..."

# 激活虚拟环境（如果存在）
if [ -d "venv" ]; then
    echo "激活虚拟环境..."
    source venv/bin/activate
fi

# 检查配置文件
if [ ! -f ".env" ]; then
    echo "错误: .env文件不存在"
    echo "请复制env-example.txt为.env并填写配置"
    exit 1
fi

# 创建日志目录
mkdir -p logs

# 启动服务
echo "启动服务在 http://0.0.0.0:8001"
echo "Web界面: http://localhost:8001"
echo "API文档: http://localhost:8001/docs"
echo ""
echo "按Ctrl+C停止服务"
echo ""

python -m src.api.main


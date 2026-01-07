# 服务器管理指南

本文档介绍如何管理 POSPro 智能库存管理 Agent 的 API 服务器。

## 📋 目录

- [启动服务器](#启动服务器)
- [检查服务状态](#检查服务状态)
- [停止服务器](#停止服务器)
- [重启服务器](#重启服务器)
- [故障排查](#故障排查)
- [配置选项](#配置选项)

## 启动服务器

### 使用脚本启动

**macOS/Linux:**
```bash
cd /path/to/ec-assistant
./scripts/start_server.sh
```

**Windows:**
```cmd
cd C:\path\to\ec-assistant
.\scripts\start_server.bat
```

### 手动启动

如果脚本无法使用，可以手动启动：

```bash
# 加载环境变量
export $(cat .env | xargs)

# 启动服务器
uvicorn src.api.main:app --host 0.0.0.0 --port 8001 --reload
```

### 启动输出示例

```
正在启动POSPro库存管理Agent API服务...
启动服务在 http://0.0.0.0:8001
Web界面: http://localhost:8001
API文档: http://localhost:8001/docs

按Ctrl+C停止服务

INFO:     Uvicorn running on http://0.0.0.0:8001 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using WatchFiles
INFO:     Application startup complete.
2026-01-07 13:00:00 | INFO | Agent初始化完成
```

## 检查服务状态

### 使用脚本检查

**macOS/Linux:**
```bash
./scripts/status.sh
```

**Windows:**
```cmd
.\scripts\status.bat
```

### 状态输出示例

```
检查POSPro库存管理Agent API服务状态...

✅ 服务正在运行

进程信息:
  PID  PPID USER       TIME COMMAND
13670 13668 colin   0:00.76 /path/to/python -m src.api.main

端口状态:
python3 13670 colin  5u  IPv4 0x...  TCP *:8001 (LISTEN)

服务健康检查:
✅ 服务健康 (HTTP 200)

{
    "status": "healthy",
    "agent_initialized": true
}

访问地址:
  - Web界面: http://127.0.0.1:8001
  - API文档: http://127.0.0.1:8001/docs
  - 健康检查: http://127.0.0.1:8001/health
```

### 使用API检查

```bash
# 使用curl
curl http://127.0.0.1:8001/health

# 预期响应
{
    "status": "healthy",
    "agent_initialized": true
}
```

## 停止服务器

### 使用脚本停止

**macOS/Linux:**
```bash
./scripts/stop_server.sh
```

**Windows:**
```cmd
.\scripts\stop_server.bat
```

### 停止输出示例

```
正在停止POSPro库存管理Agent API服务...
找到以下进程: 13670

进程信息 (PID: 13670):
  PID COMMAND
13670 /path/to/python -m src.api.main

正在停止进程...
✓ 已发送停止信号到进程 13670
✅ 服务已成功停止
```

### 手动停止

如果脚本无法使用：

**macOS/Linux:**
```bash
# 查找进程
lsof -ti :8001

# 停止进程（替换 <PID> 为实际的进程ID）
kill -15 <PID>

# 如果上述命令无效，使用强制停止
kill -9 <PID>
```

**Windows:**
```cmd
# 查找进程
netstat -ano | findstr :8001

# 停止进程（替换 <PID> 为实际的进程ID）
taskkill /PID <PID> /F
```

## 重启服务器

### 使用脚本重启

**macOS/Linux:**
```bash
./scripts/restart_server.sh
```

**Windows:**
```cmd
.\scripts\restart_server.bat
```

重启脚本会：
1. 停止当前运行的服务器
2. 等待2秒
3. 启动新的服务器实例

## 故障排查

### 问题1：端口已被占用

**错误信息:**
```
ERROR: [Errno 48] Address already in use
```

**解决方法:**

1. 检查是否已有服务在运行：
   ```bash
   ./scripts/status.sh
   ```

2. 如果有，先停止它：
   ```bash
   ./scripts/stop_server.sh
   ```

3. 或者查找占用端口的进程并停止：
   ```bash
   # macOS/Linux
   lsof -ti :8001 | xargs kill -9
   
   # Windows
   netstat -ano | findstr :8001
   taskkill /PID <PID> /F
   ```

### 问题2：Agent初始化失败

**错误信息:**
```
ERROR | Agent初始化失败: ...
```

**解决方法:**

1. 检查环境变量配置：
   ```bash
   cat .env
   ```

2. 确保必要的环境变量已设置：
   - `POSPRO_API_URL`
   - `POSPRO_API_TOKEN`
   - `OPENAI_API_KEY` 或其他LLM的API密钥
   - `LLM_MODEL`

3. 测试Laravel API连接：
   ```bash
   curl -H "Authorization: Bearer YOUR_TOKEN" \
        http://your-pospro-api-url/api/agent/warehouses
   ```

### 问题3：依赖包问题

**错误信息:**
```
ImportError: cannot import name '...'
ModuleNotFoundError: No module named '...'
```

**解决方法:**

1. 确保虚拟环境已激活：
   ```bash
   source venv/bin/activate  # macOS/Linux
   .\venv\Scripts\activate   # Windows
   ```

2. 重新安装依赖：
   ```bash
   pip install -r requirements.txt --upgrade
   ```

3. 如果问题持续，清理并重新创建虚拟环境：
   ```bash
   rm -rf venv
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

### 问题4：服务启动但无响应

**症状:** 服务显示已启动，但无法访问网页或API

**解决方法:**

1. 检查防火墙设置，确保8001端口未被阻止

2. 尝试使用不同的主机地址：
   ```bash
   # 编辑 .env
   FASTAPI_HOST=127.0.0.1  # 或 0.0.0.0
   ```

3. 检查服务器日志：
   ```bash
   # 如果使用后台运行，查看终端输出文件
   tail -f ~/.cursor/projects/.../terminals/*.txt
   ```

### 问题5：权限问题

**错误信息:**
```
Permission denied: './scripts/start_server.sh'
```

**解决方法:**

```bash
# macOS/Linux: 添加执行权限
chmod +x scripts/*.sh
```

## 配置选项

### 环境变量

在 `.env` 文件中可以配置以下选项：

```ini
# 服务器配置
FASTAPI_HOST=0.0.0.0      # 监听地址（0.0.0.0=所有网卡，127.0.0.1=仅本地）
FASTAPI_PORT=8001          # 监听端口

# POSPro API配置
POSPRO_API_URL=http://localhost:8000
POSPRO_API_TOKEN=your_token

# LLM配置
OPENAI_API_KEY=sk-...
LLM_MODEL=gpt-4
LLM_TEMPERATURE=0

# Agent配置
MAX_ITERATIONS=10          # Agent最大迭代次数
ENABLE_VERBOSE=true        # 是否启用详细日志
```

### 启动参数

可以在启动脚本中修改 uvicorn 的参数：

```bash
# 修改 scripts/start_server.sh
uvicorn src.api.main:app \
    --host $FASTAPI_HOST \
    --port $FASTAPI_PORT \
    --reload \              # 开发模式：代码改动自动重载
    --workers 4 \           # 生产模式：工作进程数
    --log-level info        # 日志级别：debug/info/warning/error
```

## 生产环境部署

生产环境建议使用以下配置：

### 1. 使用Gunicorn + Uvicorn Workers

```bash
# 安装gunicorn
pip install gunicorn

# 启动命令
gunicorn src.api.main:app \
    -w 4 \
    -k uvicorn.workers.UvicornWorker \
    -b 0.0.0.0:8001 \
    --access-logfile - \
    --error-logfile -
```

### 2. 使用Systemd服务（Linux）

创建 `/etc/systemd/system/ec-assistant.service`：

```ini
[Unit]
Description=POSPro Inventory Agent API
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/path/to/ec-assistant
Environment="PATH=/path/to/ec-assistant/venv/bin"
ExecStart=/path/to/ec-assistant/venv/bin/gunicorn src.api.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8001
Restart=always

[Install]
WantedBy=multi-user.target
```

启用并启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable ec-assistant
sudo systemctl start ec-assistant
sudo systemctl status ec-assistant
```

### 3. 使用Nginx反向代理

Nginx配置示例：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # WebSocket支持
    location /ws {
        proxy_pass http://127.0.0.1:8001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

## 监控和日志

### 查看实时日志

```bash
# 如果使用脚本启动（前台）
./scripts/start_server.sh  # 日志会直接输出到终端

# 如果使用systemd
sudo journalctl -u ec-assistant -f

# 如果使用Docker
docker logs -f ec-assistant-container
```

### 日志位置

- 应用日志：默认输出到终端/标准输出
- 可以通过修改 `src/utils/logger.py` 配置日志文件

### 性能监控

可以使用以下工具监控服务性能：

- **htop/top**: 监控CPU和内存使用
- **netstat/lsof**: 监控网络连接
- **prometheus + grafana**: 专业监控解决方案

---

如有其他问题，请查阅 [完整文档](./README.md) 或提交 Issue。


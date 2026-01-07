# 服务管理脚本

本目录包含用于管理 POSPro 智能库存管理 Agent API 服务器的便捷脚本。

## 📜 脚本列表

### macOS/Linux 脚本

| 脚本 | 功能 | 使用方法 |
|------|------|----------|
| `start_server.sh` | 启动服务器 | `./scripts/start_server.sh` |
| `stop_server.sh` | 停止服务器 | `./scripts/stop_server.sh` |
| `restart_server.sh` | 重启服务器 | `./scripts/restart_server.sh` |
| `status.sh` | 检查服务状态 | `./scripts/status.sh` |

### Windows 脚本

| 脚本 | 功能 | 使用方法 |
|------|------|----------|
| `start_server.bat` | 启动服务器 | `.\scripts\start_server.bat` |
| `stop_server.bat` | 停止服务器 | `.\scripts\stop_server.bat` |
| `restart_server.bat` | 重启服务器 | `.\scripts\restart_server.bat` |
| `status.bat` | 检查服务状态 | `.\scripts\status.bat` |

## 🚀 快速开始

### 1. 启动服务

```bash
# macOS/Linux
./scripts/start_server.sh

# Windows
.\scripts\start_server.bat
```

服务将在 `http://127.0.0.1:8001` 启动。

### 2. 检查状态

```bash
# macOS/Linux
./scripts/status.sh

# Windows
.\scripts\status.bat
```

输出示例：
```
✅ 服务正在运行

进程信息:
  PID  PPID USER    TIME COMMAND
12345 12344 user  0:00.76 /path/to/python -m src.api.main

服务健康检查:
✅ 服务健康 (HTTP 200)

访问地址:
  - Web界面: http://127.0.0.1:8001
  - API文档: http://127.0.0.1:8001/docs
```

### 3. 停止服务

```bash
# macOS/Linux
./scripts/stop_server.sh

# Windows
.\scripts\stop_server.bat
```

输出示例：
```
正在停止POSPro库存管理Agent API服务...
找到以下进程: 12345
✓ 已发送停止信号到进程 12345
✅ 服务已成功停止
```

### 4. 重启服务

```bash
# macOS/Linux
./scripts/restart_server.sh

# Windows
.\scripts\restart_server.bat
```

## 🔧 脚本详情

### start_server.sh / start_server.bat

**功能:**
- 从 `.env` 文件加载环境变量
- 启动 FastAPI 应用（使用 uvicorn）
- 支持热重载（开发模式）

**默认配置:**
- Host: 0.0.0.0
- Port: 8001
- Reload: 启用

**自定义配置:**

在 `.env` 文件中设置：
```ini
FASTAPI_HOST=127.0.0.1
FASTAPI_PORT=8080
```

### stop_server.sh / stop_server.bat

**功能:**
- 智能查找运行中的服务进程
- 优雅停止（SIGTERM）
- 如果优雅停止失败，强制停止（SIGKILL）

**查找进程的两种方式:**
1. 通过进程名匹配（uvicorn/src.api.main）
2. 通过监听端口查找（默认8001）

### restart_server.sh / restart_server.bat

**功能:**
- 先停止当前服务
- 等待2秒
- 重新启动服务

**适用场景:**
- 更新代码后
- 修改配置后
- 服务异常需要重启

### status.sh / status.bat

**功能:**
- 检查服务进程是否运行
- 显示进程详细信息
- 检查端口占用情况
- 调用 `/health` API 验证服务健康
- 显示访问地址

**状态码:**
- 退出码 0：服务正在运行
- 退出码 1：服务未运行

## 🐛 故障排查

### 问题：脚本没有执行权限（macOS/Linux）

```bash
chmod +x scripts/*.sh
```

### 问题：端口已被占用

```bash
# 先停止现有服务
./scripts/stop_server.sh

# 或手动查找并停止进程
lsof -ti :8001 | xargs kill -9  # macOS/Linux
```

### 问题：找不到 uvicorn 命令

确保虚拟环境已激活：
```bash
source venv/bin/activate  # macOS/Linux
.\venv\Scripts\activate   # Windows
```

### 问题：环境变量未加载

检查 `.env` 文件是否存在且格式正确：
```bash
cat .env  # macOS/Linux
type .env  # Windows
```

## 📝 日志和调试

### 查看服务日志

前台启动（直接查看日志）：
```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8001
```

### 调试模式

在 `.env` 中设置：
```ini
ENABLE_VERBOSE=true
```

### 检查 Agent 初始化

服务启动时会输出：
```
2026-01-07 13:00:00 | INFO | 正在初始化Agent...
2026-01-07 13:00:00 | INFO | LaravelAPIClient初始化完成
2026-01-07 13:00:00 | INFO | LLM初始化完成: gpt-4
2026-01-07 13:00:00 | INFO | 工具初始化完成，共14个工具
2026-01-07 13:00:00 | INFO | InventoryAgent初始化完成
2026-01-07 13:00:00 | INFO | Agent初始化完成
```

## 🔗 相关文档

- [服务器管理完整指南](../docs/SERVER_MANAGEMENT.md)
- [部署文档](../docs/DEPLOYMENT.md)
- [项目README](../README.md)

## 💡 提示

1. **开发环境**: 使用 `start_server.sh` 启动，支持热重载
2. **生产环境**: 参考 [DEPLOYMENT.md](../docs/DEPLOYMENT.md) 使用 Gunicorn + Systemd
3. **定期检查**: 可以设置 cron job 定期运行 `status.sh` 监控服务健康
4. **安全性**: 生产环境建议配置 API Key 认证和 HTTPS

---

如有问题，请查阅 [服务器管理指南](../docs/SERVER_MANAGEMENT.md)


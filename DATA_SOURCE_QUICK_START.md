# 🚀 数据源配置快速开始

支持 **API** 和 **数据库直连** 两种方式，一键切换！

---

## ⚡ 1分钟快速配置

### 方式 1: 使用 API（默认，推荐生产环境）

编辑 `.env`：
```ini
DATA_SOURCE=api
POSPRO_API_URL=http://localhost:8000
POSPRO_API_TOKEN=your_token
```

### 方式 2: 使用数据库直连（高性能，推荐开发环境）

编辑 `.env`：
```ini
DATA_SOURCE=database
DB_HOST=localhost
DB_PORT=3306
DB_DATABASE=pospro
DB_USER=root
DB_PASSWORD=your_password
```

### 重启服务

```bash
./scripts/restart_server.sh
```

✅ **完成！** 数据源已切换。

---

## 📊 性能对比

| 数据源 | 响应时间 | 性能提升 |
|--------|---------|---------|
| API | 500-800ms | - |
| 数据库 | 50-100ms | **5-10倍** ⚡ |

---

## 🔍 如何验证

查看启动日志：

**API 方式**:
```
初始化InventoryAgent (数据源: api)...
LaravelAPIClient初始化完成，API地址: http://localhost:8000
```

**数据库方式**:
```
初始化InventoryAgent (数据源: database)...
DatabaseClient初始化完成，数据库: pospro@localhost:3306
```

---

## 💻 在代码中使用

### API 方式
```python
from src.agent.inventory_agent import InventoryAgent

agent = InventoryAgent(
    laravel_api_url="http://localhost:8000",
    laravel_api_token="your_token",
    data_source="api"  # 默认值，可省略
)
```

### 数据库方式
```python
agent = InventoryAgent(
    data_source="database",
    db_config={
        'host': 'localhost',
        'port': 3306,
        'database': 'pospro',
        'user': 'root',
        'password': 'password'
    }
)
```

---

## 🎯 推荐场景

### 使用 API ✅
- ✅ 生产环境
- ✅ 需要权限控制
- ✅ 跨网络访问

### 使用数据库 ⚡
- ✅ 开发/测试环境
- ✅ 高性能要求
- ✅ 内网部署

---

## 🔄 无缝切换

只需修改 `.env` 中的 `DATA_SOURCE`：
```bash
# 改为 database
DATA_SOURCE=database

# 或改为 api
DATA_SOURCE=api
```

然后重启：
```bash
./scripts/restart_server.sh
```

---

## 📚 详细文档

- **完整指南**: [docs/DATA_SOURCE_CONFIGURATION.md](docs/DATA_SOURCE_CONFIGURATION.md)
- **功能总结**: [DATA_SOURCE_SUMMARY.md](DATA_SOURCE_SUMMARY.md)

---

**就这么简单！** 🎉


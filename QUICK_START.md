# 🚀 快速开始指南

POSPro 智能库存管理 Agent - 5分钟快速上手

## 📦 安装

### 1. 克隆项目（如果还没有）

```bash
git clone <repository-url>
cd ec-assistant
```

### 2. 创建虚拟环境并安装依赖

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
source venv/bin/activate  # macOS/Linux
.\venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
# 复制配置文件模板
cp env-example.txt .env

# 编辑 .env 文件，填写您的配置
nano .env  # 或使用其他编辑器
```

最少需要配置：
```ini
# POSPro API
POSPRO_API_URL=http://your-pospro-url.com
POSPRO_API_TOKEN=your_api_token

# LLM（根据您使用的模型选择一个）
OPENAI_API_KEY=sk-...          # 如果使用OpenAI
# 或
ZHIPUAI_API_KEY=...            # 如果使用智谱AI
LLM_MODEL=gpt-4                # 或 glm-4
```

## 🎮 服务管理

### 启动服务

```bash
# macOS/Linux
./scripts/start_server.sh

# Windows
.\scripts\start_server.bat
```

服务启动后，您将看到：
```
正在启动POSPro库存管理Agent API服务...
启动服务在 http://0.0.0.0:8001
Web界面: http://localhost:8001
API文档: http://localhost:8001/docs

✅ Agent初始化完成
```

### 检查服务状态

```bash
# macOS/Linux
./scripts/status.sh

# Windows
.\scripts\status.bat
```

### 停止服务

```bash
# macOS/Linux
./scripts/stop_server.sh

# Windows
.\scripts\stop_server.bat
```

### 重启服务

```bash
# macOS/Linux
./scripts/restart_server.sh

# Windows
.\scripts\restart_server.bat
```

## 🌐 访问方式

服务启动后，您可以通过以下方式访问：

### 1. Web Chatbot 界面
在浏览器中打开：
```
http://127.0.0.1:8001
```

### 2. API 文档
```
http://127.0.0.1:8001/docs      # Swagger UI
http://127.0.0.1:8001/redoc     # ReDoc
```

### 3. 健康检查
```bash
curl http://127.0.0.1:8001/health
```

## 💬 使用示例

### 1. Web界面聊天

1. 打开浏览器访问 `http://127.0.0.1:8001`
2. 在输入框输入您的问题，例如：
   - "帮我检查一下低库存的产品"
   - "分析一下仓库1的库存健康状况"
   - "哪些产品需要补货？"
3. 点击"发送"按钮
4. Agent会分析并返回结果

### 2. API调用示例

#### 聊天接口

```bash
curl -X POST "http://127.0.0.1:8001/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "请帮我检查一下低库存的产品"
  }'
```

#### 获取调货建议

```bash
curl -X POST "http://127.0.0.1:8001/api/suggest/transfers" \
  -H "Content-Type: application/json" \
  -d '{}'
```

#### 获取补货建议

```bash
curl -X POST "http://127.0.0.1:8001/api/suggest/restocks" \
  -H "Content-Type: application/json" \
  -d '{}'
```

#### 产品分析

```bash
curl -X POST "http://127.0.0.1:8001/api/analyze/product" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1
  }'
```

### 3. JavaScript集成

```javascript
// 聊天接口
async function chatWithAgent(message) {
    const response = await fetch('http://127.0.0.1:8001/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message })
    });
    const data = await response.json();
    return data;
}

// 使用
chatWithAgent("帮我看看仓库1的库存情况")
    .then(data => console.log(data.response));

// 获取调货建议
async function getTransferSuggestions() {
    const response = await fetch('http://127.0.0.1:8001/api/suggest/transfers', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({})
    });
    return await response.json();
}
```

### 4. Python集成

```python
import requests

# 聊天接口
def chat_with_agent(message):
    response = requests.post(
        'http://127.0.0.1:8001/api/chat',
        json={'message': message}
    )
    return response.json()

# 使用
result = chat_with_agent("帮我检查低库存产品")
print(result['response'])

# 获取补货建议
def get_restock_suggestions(warehouse_id=None):
    data = {}
    if warehouse_id:
        data['warehouse_id'] = warehouse_id
    
    response = requests.post(
        'http://127.0.0.1:8001/api/suggest/restocks',
        json=data
    )
    return response.json()

# 使用
suggestions = get_restock_suggestions()
if suggestions['success']:
    print(suggestions['output'])
```

## 🔧 常见问题

### Q1: 端口被占用怎么办？

**方法1**: 先停止现有服务
```bash
./scripts/stop_server.sh
```

**方法2**: 修改端口
编辑 `.env` 文件：
```ini
FASTAPI_PORT=8080  # 改为其他端口
```

### Q2: Agent初始化失败？

检查以下配置：
1. ✅ `POSPRO_API_URL` 是否正确且可访问
2. ✅ `POSPRO_API_TOKEN` 是否有效
3. ✅ LLM API密钥是否正确
4. ✅ 网络连接是否正常

测试POSPro API连接：
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
     $POSPRO_API_URL/api/agent/warehouses
```

### Q3: 导入错误（ImportError）？

确保虚拟环境已激活并安装所有依赖：
```bash
source venv/bin/activate
pip install -r requirements.txt --upgrade
```

### Q4: 如何查看详细日志？

在 `.env` 中启用详细日志：
```ini
ENABLE_VERBOSE=true
```

然后重启服务。

## 📚 下一步

- 📖 阅读 [完整README](./README.md) 了解项目详情
- 🔧 查看 [服务器管理指南](./docs/SERVER_MANAGEMENT.md) 了解高级配置
- 🚀 阅读 [部署文档](./docs/DEPLOYMENT.md) 准备生产环境
- 🏗️ 查看 [架构文档](./docs/ARCHITECTURE.md) 了解系统设计
- 📡 阅读 [API集成指南](./docs/API_INTEGRATION.md) 集成到您的系统

## 💡 提示

1. 开发时使用 `./scripts/start_server.sh`，支持热重载
2. 修改代码后无需重启，服务会自动重新加载
3. 生产环境请参考 [DEPLOYMENT.md](./docs/DEPLOYMENT.md)
4. 建议配置API Key认证保护您的服务

## 🆘 需要帮助？

- 查看 [故障排查指南](./docs/SERVER_MANAGEMENT.md#故障排查)
- 提交 Issue
- 查阅项目文档

---

**祝您使用愉快！** 🎉


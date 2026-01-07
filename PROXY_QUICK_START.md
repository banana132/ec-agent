# 🚀 LLM 代理快速配置

根据您提供的示例配置 LLM 代理服务。

## ⚡ 快速配置（1分钟）

### 1. 编辑 `.env` 文件

```bash
vim .env
```

添加以下配置：

```ini
# 您的示例配置
OPENAI_API_KEY=your_token
LLM_MODEL=glm-4.7
LLM_BASE_URL=http://v2.open.venus.oa.com/llmproxy
```

### 2. 重启服务

```bash
./scripts/restart_server.sh
```

### 3. 验证配置

检查日志，确认看到：

```
LLM初始化完成: model=glm-4.7, temperature=..., base_url=http://v2.open.venus.oa.com/llmproxy
```

✅ **完成！** 现在您的 Agent 将通过代理访问 GLM 模型。

---

## 📝 完整配置示例

```ini
# ============================================
# POSPro API 配置
# ============================================
POSPRO_API_URL=http://your-pospro-api.com
POSPRO_API_TOKEN=your_pospro_token

# ============================================
# LLM 配置（根据您的示例）
# ============================================
OPENAI_API_KEY=your_token
LLM_MODEL=glm-4.7
LLM_TEMPERATURE=1.0
LLM_TOP_P=0.95
LLM_BASE_URL=http://v2.open.venus.oa.com/llmproxy  # 代理地址

# ============================================
# Agent 配置
# ============================================
MAX_ITERATIONS=10
ENABLE_VERBOSE=false

# ============================================
# 服务器配置
# ============================================
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8001
```

---

## 💻 代码使用

### 自动从 .env 加载（推荐）

配置好 `.env` 后，直接使用：

```python
from src.agent.inventory_agent import InventoryAgent

# 配置自动从 .env 加载
agent = InventoryAgent(
    laravel_api_url="http://your-api.com",
    laravel_api_token="your_token"
)

# 使用（对应您的示例）
result = agent.analyze("你好！你是谁啊")
print(result['output'])
```

### 手动指定代理

```python
agent = InventoryAgent(
    laravel_api_url="http://your-api.com",
    laravel_api_token="your_token",
    llm_model="glm-4.7",
    temperature=1.0,
    top_p=0.95,
    llm_base_url="http://v2.open.venus.oa.com/llmproxy"  # 手动指定
)
```

---

## 🔍 对比：直接调用 vs 使用 Agent

### 您的原始代码

```python
import os
from openai import OpenAI

os.environ['OPENAI_API_KEY'] = "your token"
client = OpenAI(base_url="http://v2.open.venus.oa.com/llmproxy")

response = client.chat.completions.create(
    model="glm-4.7",
    messages=[
        {"role": "user", "content": "你好！你是谁啊"}
    ]
)
print(response.choices[0].message.content)
```

### 使用 Agent（功能更强大）

```python
from src.agent.inventory_agent import InventoryAgent

agent = InventoryAgent(
    laravel_api_url="http://your-api.com",
    laravel_api_token="your_token"
    # 其他配置从 .env 自动加载
)

# 相同的效果，但有更多功能：
# - 自动调用库存工具
# - 自动分析数据
# - 记忆对话上下文
# - 生成结构化建议
result = agent.analyze("你好！你是谁啊")
print(result['output'])
```

---

## ✅ 验证代理是否工作

### 方法 1: 查看启动日志

```bash
./scripts/start_server.sh
```

看到这行表示成功：
```
LLM初始化完成: model=glm-4.7, temperature=1.0, base_url=http://v2.open.venus.oa.com/llmproxy
```

### 方法 2: 测试 API

```bash
curl -X POST "http://127.0.0.1:8001/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "你好"}'
```

如果返回正常响应，说明代理配置成功。

### 方法 3: 检查服务状态

```bash
./scripts/status.sh
```

---

## 🛠️ 故障排查

### 问题：连接超时

```bash
# 测试代理是否可达
curl -v http://v2.open.venus.oa.com/llmproxy
```

### 问题：认证失败

检查 API Key：
```bash
echo $OPENAI_API_KEY
```

### 问题：模型不支持

确认代理支持的模型列表，常见的有：
- `glm-4`
- `glm-4.7`
- `glm-4-plus`
- `gpt-4`
- `gpt-3.5-turbo`

---

## 📚 更多信息

- **详细代理配置**: [docs/LLM_PROXY_SETUP.md](docs/LLM_PROXY_SETUP.md)
- **LLM 参数配置**: [docs/LLM_CONFIGURATION.md](docs/LLM_CONFIGURATION.md)
- **完整总结**: [LLM_PROXY_SUMMARY.md](LLM_PROXY_SUMMARY.md)
- **项目说明**: [README.md](README.md)

---

## 🎯 支持的所有 LLM 参数

现在您可以配置：

| 参数 | 环境变量 | 说明 |
|------|---------|------|
| 模型名称 | `LLM_MODEL` | gpt-4, glm-4.7 等 |
| 温度 | `LLM_TEMPERATURE` | 0-2，控制随机性 |
| 核采样 | `LLM_TOP_P` | 0-1，控制多样性 |
| **代理地址** | **`LLM_BASE_URL`** | **http://proxy.com/llm** |

---

**准备就绪！** 🎉

您的配置：
```
LLM_MODEL=glm-4.7
LLM_BASE_URL=http://v2.open.venus.oa.com/llmproxy
```

现在可以通过代理访问 GLM 模型了！


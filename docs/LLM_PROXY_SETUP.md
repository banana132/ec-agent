# LLM 代理配置指南

本文档说明如何配置 LLM 代理（Proxy），以便通过企业内部网关或特定代理服务访问大语言模型。

## 📋 适用场景

以下情况需要配置 LLM 代理：

1. **企业内部网络**: 需要通过企业网关访问外部 LLM 服务
2. **统一接口**: 使用统一的代理服务访问多个不同的 LLM 提供商
3. **负载均衡**: 通过代理实现请求的负载均衡和限流
4. **监控审计**: 通过代理层记录和监控 LLM 调用
5. **成本控制**: 通过代理层实现统一的计费和配额管理

## 🚀 快速开始

### 1. 基础配置

在 `.env` 文件中添加代理地址：

```ini
# LLM 基础配置
OPENAI_API_KEY=your_api_token
LLM_MODEL=glm-4

# 代理配置（新增）
LLM_BASE_URL=http://v2.open.venus.oa.com/llmproxy
```

### 2. 重启服务

```bash
./scripts/restart_server.sh
```

服务启动后会看到日志：
```
LLM初始化完成: model=glm-4, temperature=0, base_url=http://v2.open.venus.oa.com/llmproxy
```

### 3. 验证配置

```bash
# 检查服务状态
./scripts/status.sh

# 测试 API
curl -X POST "http://127.0.0.1:8001/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "你好"}'
```

## 📝 详细配置

### 环境变量说明

```ini
# ============================================
# LLM 代理完整配置示例
# ============================================

# 1. API 密钥（必需）
OPENAI_API_KEY=your_token_here

# 2. 模型选择（必需）
LLM_MODEL=glm-4
# 或其他模型：gpt-4, gpt-3.5-turbo, glm-4-plus 等

# 3. 代理地址（可选）
# 如果不设置，将直接访问 OpenAI 官方 API
LLM_BASE_URL=http://v2.open.venus.oa.com/llmproxy

# 4. 其他参数（可选）
LLM_TEMPERATURE=0      # 温度参数
LLM_TOP_P=0.9         # 核采样参数
```

### 代理 URL 格式

代理地址应该是完整的 HTTP(S) URL：

```ini
# HTTP 代理
LLM_BASE_URL=http://proxy.example.com/llmproxy

# HTTPS 代理（推荐）
LLM_BASE_URL=https://proxy.example.com/llmproxy

# 带端口的代理
LLM_BASE_URL=http://proxy.example.com:8080/llmproxy
```

## 💻 代码中使用

### 方式 1: 使用环境变量（推荐）

最简单的方式是通过 `.env` 配置，启动服务时自动加载：

```bash
# .env 文件
LLM_BASE_URL=http://v2.open.venus.oa.com/llmproxy

# 启动服务
./scripts/start_server.sh
```

### 方式 2: 代码中直接指定

```python
from src.agent.inventory_agent import InventoryAgent

# 创建使用代理的 Agent
agent = InventoryAgent(
    laravel_api_url="http://your-api.com",
    laravel_api_token="your_token",
    llm_model="glm-4",
    temperature=0,
    llm_base_url="http://v2.open.venus.oa.com/llmproxy"  # 指定代理
)

# 使用 Agent
result = agent.analyze("帮我检查库存")
print(result['output'])
```

### 方式 3: 动态切换代理

```python
from src.agent.inventory_agent import InventoryAgent

# 生产环境 - 使用代理
agent_prod = InventoryAgent(
    laravel_api_url="http://api.example.com",
    laravel_api_token="token",
    llm_model="glm-4",
    llm_base_url="http://v2.open.venus.oa.com/llmproxy"
)

# 开发环境 - 直连（不使用代理）
agent_dev = InventoryAgent(
    laravel_api_url="http://api.example.com",
    laravel_api_token="token",
    llm_model="gpt-4",
    llm_base_url=None  # 或不传此参数
)
```

## 🔧 常见场景

### 场景 1: 企业内网通过网关访问

**需求**: 企业内部必须通过统一网关访问外部 LLM

**配置**:
```ini
OPENAI_API_KEY=your_company_token
LLM_MODEL=glm-4
LLM_BASE_URL=http://internal-gateway.company.com/llm-proxy
```

### 场景 2: 使用智谱 AI GLM 模型

**需求**: 通过代理访问智谱 AI 的 GLM 系列模型

**配置**:
```ini
OPENAI_API_KEY=your_zhipuai_token
LLM_MODEL=glm-4
LLM_BASE_URL=http://v2.open.venus.oa.com/llmproxy
LLM_TEMPERATURE=1.0
LLM_TOP_P=0.95
```

**对应的直接调用示例**:
```python
import os
from openai import OpenAI

os.environ['OPENAI_API_KEY'] = "your_token"
client = OpenAI(base_url="http://v2.open.venus.oa.com/llmproxy")

response = client.chat.completions.create(
    model="glm-4",
    messages=[{"role": "user", "content": "你好！"}]
)
print(response.choices[0].message.content)
```

### 场景 3: 多环境配置

**需求**: 开发、测试、生产环境使用不同的代理

**开发环境 (`.env.dev`)**:
```ini
LLM_MODEL=gpt-3.5-turbo
LLM_BASE_URL=http://dev-proxy.example.com/llm
```

**生产环境 (`.env.prod`)**:
```ini
LLM_MODEL=gpt-4
LLM_BASE_URL=http://prod-proxy.example.com/llm
```

部署时复制相应的配置：
```bash
# 部署到生产
cp .env.prod .env
./scripts/restart_server.sh
```

### 场景 4: 不使用代理（直连 OpenAI）

**需求**: 直接连接 OpenAI 官方 API，不通过代理

**配置**:
```ini
OPENAI_API_KEY=sk-...
LLM_MODEL=gpt-4
# LLM_BASE_URL=  # 不设置或注释掉
```

## 🔍 故障排查

### 问题 1: 连接超时

**症状**:
```
Error: Connection timeout
```

**可能原因**:
1. 代理地址不可达
2. 网络防火墙阻止
3. 代理服务未启动

**解决方法**:
```bash
# 1. 测试代理地址是否可达
curl -v http://v2.open.venus.oa.com/llmproxy

# 2. 检查网络连接
ping v2.open.venus.oa.com

# 3. 查看服务日志
tail -f logs/agent.log
```

### 问题 2: 认证失败

**症状**:
```
Error: Authentication failed
```

**可能原因**:
1. API Key 错误
2. API Key 未在代理服务注册
3. API Key 已过期

**解决方法**:
```bash
# 1. 验证 API Key
echo $OPENAI_API_KEY

# 2. 测试 API Key
curl -X POST "http://v2.open.venus.oa.com/llmproxy/v1/chat/completions" \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"glm-4","messages":[{"role":"user","content":"test"}]}'
```

### 问题 3: 代理返回错误

**症状**:
```
Error: 502 Bad Gateway
```

**可能原因**:
1. 代理服务内部错误
2. 后端 LLM 服务不可用
3. 请求格式不正确

**解决方法**:
1. 检查代理服务状态
2. 查看代理服务日志
3. 联系代理服务管理员

### 问题 4: 模型不支持

**症状**:
```
Error: Model not found
```

**可能原因**:
1. 代理不支持该模型
2. 模型名称拼写错误

**解决方法**:
```ini
# 确认代理支持的模型列表
# 常见模型：
LLM_MODEL=gpt-4
# LLM_MODEL=gpt-3.5-turbo
# LLM_MODEL=glm-4
# LLM_MODEL=glm-4-plus
```

## 🔐 安全建议

### 1. 保护 API Key

```bash
# ❌ 不要直接暴露在代码中
llm_model="gpt-4"
api_key="sk-xxx..."  # 危险！

# ✅ 使用环境变量
export OPENAI_API_KEY="sk-xxx..."
```

### 2. 使用 HTTPS

```ini
# ❌ HTTP 不安全
LLM_BASE_URL=http://proxy.example.com/llm

# ✅ HTTPS 更安全
LLM_BASE_URL=https://proxy.example.com/llm
```

### 3. 限制访问权限

```bash
# 设置 .env 文件权限
chmod 600 .env

# 确保只有应用用户可以读取
chown app-user:app-group .env
```

### 4. 审计日志

启用详细日志以追踪 LLM 调用：

```ini
ENABLE_VERBOSE=true
```

## 📊 性能优化

### 1. 代理选择

- **就近原则**: 选择地理位置接近的代理
- **负载均衡**: 使用支持负载均衡的代理
- **缓存**: 启用代理层缓存（如果支持）

### 2. 超时配置

```python
# 在代理层或客户端设置合理的超时时间
agent = InventoryAgent(
    ...,
    llm_base_url="http://proxy.example.com/llm",
    # 注意：ChatOpenAI 支持 timeout 参数
)
```

### 3. 重试策略

代理通常会自动处理重试，但可以在应用层配置：

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10)
)
def call_llm_with_retry():
    return agent.analyze("query")
```

## 📝 配置示例汇总

### 完整的生产环境配置

```ini
# ============================================
# 生产环境 LLM 配置
# ============================================

# POSPro API
POSPRO_API_URL=https://api.pospro.example.com
POSPRO_API_TOKEN=your_pospro_token

# LLM 配置
OPENAI_API_KEY=your_company_llm_token
LLM_MODEL=glm-4
LLM_TEMPERATURE=0
LLM_TOP_P=0.95
LLM_BASE_URL=https://llm-proxy.company.com/api

# Agent 配置
MAX_ITERATIONS=10
ENABLE_VERBOSE=false

# 业务规则
CRITICAL_DAYS_THRESHOLD=3
HIGH_PRIORITY_DAYS_THRESHOLD=7
MEDIUM_PRIORITY_DAYS_THRESHOLD=14

# 服务器配置
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8001
```

## 🆘 获取帮助

如果遇到问题：

1. 查看 [LLM 配置指南](./LLM_CONFIGURATION.md)
2. 检查 [故障排查指南](./SERVER_MANAGEMENT.md#故障排查)
3. 查看服务日志: `tail -f logs/agent.log`
4. 联系代理服务提供商
5. 提交 Issue

---

**最后更新**: 2026-01-07  
**版本**: 1.0.0


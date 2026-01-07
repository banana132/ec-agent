# LLM 配置指南

本文档详细说明如何配置和调整 LLM（大语言模型）参数，以优化 Agent 的行为。

## 📋 目录

- [支持的模型](#支持的模型)
- [配置参数](#配置参数)
- [参数调优指南](#参数调优指南)
- [使用示例](#使用示例)
- [常见问题](#常见问题)

## 支持的模型

### OpenAI 模型

| 模型名称 | 说明 | 适用场景 |
|---------|------|----------|
| `gpt-4` | GPT-4 最新版本 | 复杂分析、推理能力强 |
| `gpt-4-turbo` | GPT-4 Turbo | 性能和成本的平衡 |
| `gpt-3.5-turbo` | GPT-3.5 Turbo | 快速响应、成本较低 |

### 国内模型

| 模型名称 | 说明 | 适用场景 |
|---------|------|----------|
| `glm-4` | 智谱 GLM-4 | 中文理解优秀 |
| `glm-4-plus` | 智谱 GLM-4 Plus | 更强的推理能力 |

## 配置参数

### 1. `LLM_MODEL`

**说明**: 指定使用的模型名称

**类型**: 字符串

**默认值**: `gpt-4`

**示例**:
```ini
LLM_MODEL=gpt-4
# 或
LLM_MODEL=glm-4
# 或
LLM_MODEL=gpt-3.5-turbo
```

**如何选择**:
- **需要最佳质量**: `gpt-4`, `glm-4-plus`
- **平衡质量和成本**: `gpt-4-turbo`, `glm-4`
- **快速响应低成本**: `gpt-3.5-turbo`

### 2. `LLM_TEMPERATURE`

**说明**: 控制模型输出的随机性和创造性

**类型**: 浮点数

**范围**: 0.0 - 2.0

**默认值**: `0`

**效果**:
- **0.0**: 最确定性，输出一致且可预测
- **0.5-1.0**: 平衡的创造性
- **1.5-2.0**: 高度创造性和随机性

**示例**:
```ini
# 确定性输出（推荐用于库存管理）
LLM_TEMPERATURE=0

# 平衡模式
LLM_TEMPERATURE=0.7

# 创造性输出
LLM_TEMPERATURE=1.2
```

**推荐设置**:
- **库存分析、数据报告**: `0` - `0.3` （需要准确一致）
- **建议生成、问题诊断**: `0.5` - `0.7` （需要一定灵活性）
- **创意性任务**: `1.0` - `1.5` （需要多样化输出）

### 3. `LLM_TOP_P` (新增)

**说明**: 核采样参数，控制模型考虑的词汇概率范围

**类型**: 浮点数或空（None）

**范围**: 0.0 - 1.0

**默认值**: `None` （使用模型默认值）

**效果**:
- **0.1**: 只考虑概率最高的10%的词汇（输出更聚焦）
- **0.5**: 考虑概率前50%的词汇（平衡）
- **0.9**: 考虑概率前90%的词汇（输出更多样）
- **1.0**: 考虑所有词汇（最大多样性）

**示例**:
```ini
# 使用模型默认值（推荐）
# LLM_TOP_P=

# 聚焦输出
LLM_TOP_P=0.5

# 多样化输出
LLM_TOP_P=0.95
```

**推荐设置**:
- **精确任务（数据分析）**: `0.3` - `0.5` 或不设置
- **一般任务**: `0.7` - `0.9` 或不设置
- **创意任务**: `0.9` - `1.0`

### 4. API 密钥配置

根据使用的模型提供商配置相应的 API 密钥：

```ini
# OpenAI
OPENAI_API_KEY=sk-...

# 智谱AI（如果使用 GLM 模型）
ZHIPUAI_API_KEY=...
```

## 参数调优指南

### Temperature vs Top_P

这两个参数都控制输出的随机性，但方式不同：

- **Temperature**: 通过调整概率分布来控制随机性
- **Top_P**: 通过限制候选词汇范围来控制随机性

**最佳实践**:
1. **优先使用 Temperature**: 对大多数任务足够
2. **不建议同时调整**: 可能导致不可预测的结果
3. **如果使用 Top_P**: 建议将 Temperature 设为 1.0

### 针对不同任务的配置

#### 任务类型 1: 库存查询和报告

**目标**: 准确、一致的数据展示

**推荐配置**:
```ini
LLM_MODEL=gpt-4
LLM_TEMPERATURE=0
# LLM_TOP_P=  (不设置)
```

#### 任务类型 2: 调货/补货建议

**目标**: 可靠的建议，允许轻微变化

**推荐配置**:
```ini
LLM_MODEL=gpt-4
LLM_TEMPERATURE=0.3
# LLM_TOP_P=0.7  (可选)
```

#### 任务类型 3: 问题诊断和分析

**目标**: 平衡准确性和洞察力

**推荐配置**:
```ini
LLM_MODEL=gpt-4
LLM_TEMPERATURE=0.7
# LLM_TOP_P=  (不设置)
```

## 使用示例

### 1. 在 .env 文件中配置

```ini
# POSPro API
POSPRO_API_URL=http://your-api.com
POSPRO_API_TOKEN=your_token

# LLM配置 - 保守设置（推荐用于生产）
OPENAI_API_KEY=sk-...
LLM_MODEL=gpt-4
LLM_TEMPERATURE=0
# LLM_TOP_P=  # 不设置，使用默认

# LLM配置 - 平衡设置
# OPENAI_API_KEY=sk-...
# LLM_MODEL=gpt-4-turbo
# LLM_TEMPERATURE=0.5
# LLM_TOP_P=0.8

# Agent配置
MAX_ITERATIONS=10
ENABLE_VERBOSE=false
```

### 2. 在代码中直接指定

```python
from src.agent.inventory_agent import InventoryAgent

# 创建 Agent 实例，使用自定义参数
agent = InventoryAgent(
    laravel_api_url="http://your-api.com",
    laravel_api_token="your_token",
    llm_model="gpt-4",          # 指定模型
    temperature=0.3,             # 低随机性
    top_p=0.7,                   # 适度的词汇范围
    max_iterations=10,
    verbose=False
)

# 使用 Agent
result = agent.analyze("帮我检查低库存产品")
print(result['output'])
```

### 3. 针对不同场景切换配置

```python
# 场景1: 精确的数据报告
agent_precise = InventoryAgent(
    laravel_api_url=api_url,
    laravel_api_token=token,
    llm_model="gpt-4",
    temperature=0,     # 完全确定性
    top_p=None         # 使用默认
)

# 场景2: 灵活的建议生成
agent_flexible = InventoryAgent(
    laravel_api_url=api_url,
    laravel_api_token=token,
    llm_model="gpt-4",
    temperature=0.7,   # 适度随机
    top_p=0.9          # 高多样性
)

# 场景3: 成本优化（使用更便宜的模型）
agent_cost_effective = InventoryAgent(
    laravel_api_url=api_url,
    laravel_api_token=token,
    llm_model="gpt-3.5-turbo",  # 更经济的模型
    temperature=0.3,
    top_p=None
)
```

## 常见问题

### Q1: Temperature 和 Top_P 应该如何组合？

**A**: 
- **最简单**: 只使用 `temperature=0`（完全确定性）
- **推荐**: 使用 `temperature=0.3-0.7`，不设置 `top_p`
- **高级**: 如果需要精细控制，设置 `temperature=1.0` + `top_p=0.7-0.9`

### Q2: 为什么我的输出每次都不同？

**A**: 如果 `temperature > 0` 或设置了 `top_p`，模型会产生随机性。对于需要一致输出的任务，设置 `temperature=0`。

### Q3: 哪个模型最适合库存管理？

**A**: 
- **最佳质量**: `gpt-4` （推荐）
- **中文场景**: `glm-4` 或 `glm-4-plus`
- **成本优化**: `gpt-3.5-turbo` 或 `glm-4`

### Q4: 如何测试不同的配置？

**A**: 
```bash
# 方法1: 修改 .env 文件后重启服务
vim .env
./scripts/restart_server.sh

# 方法2: 在代码中创建多个 Agent 实例进行对比测试
# 见上面的"使用示例 - 场景3"
```

### Q5: Temperature=0 是否意味着完全相同的输出？

**A**: 基本是的，但不是100%保证。极少数情况下，由于浮点运算或模型更新，可能有微小差异。对于关键任务，建议添加验证机制。

### Q6: Top_P 不设置和设置为 1.0 有什么区别？

**A**: 
- **不设置（None）**: 使用模型提供商的默认值（通常是经过优化的）
- **设置为 1.0**: 明确要求考虑所有词汇

通常推荐不设置，让模型使用其默认值。

## 性能和成本考虑

### 成本对比（相对）

| 模型 | 相对成本 | 质量 | 速度 |
|------|---------|------|------|
| gpt-4 | 高 | ★★★★★ | 中 |
| gpt-4-turbo | 中高 | ★★★★☆ | 快 |
| gpt-3.5-turbo | 低 | ★★★☆☆ | 最快 |
| glm-4 | 中 | ★★★★☆ | 中 |

### 成本优化建议

1. **开发/测试环境**: 使用 `gpt-3.5-turbo` 或 `glm-4`
2. **生产环境**: 使用 `gpt-4` 或 `glm-4-plus`
3. **批量处理**: 考虑使用较便宜的模型，设置较低的 `temperature`
4. **关键决策**: 使用最好的模型（`gpt-4`），确保质量

## 监控和调试

### 查看实际使用的参数

在日志中可以看到 Agent 初始化时使用的参数：

```
2026-01-07 13:54:03 | INFO | LLM初始化完成: gpt-4 (temperature=0.7, top_p=0.9)
```

### 启用详细日志

```ini
ENABLE_VERBOSE=true
```

这将显示每次 LLM 调用的详细信息，包括输入、输出和中间步骤。

---

## 总结

- ✅ **生产环境推荐**: `gpt-4`, `temperature=0`, 不设置 `top_p`
- ✅ **开发测试推荐**: `gpt-3.5-turbo`, `temperature=0.5`, 不设置 `top_p`
- ✅ **中文场景推荐**: `glm-4`, `temperature=0.3`, 不设置 `top_p`
- ✅ **需要多样性**: 提高 `temperature` 到 0.7-1.0 或设置 `top_p=0.9`
- ✅ **需要一致性**: `temperature=0`, 不设置 `top_p`

如有其他问题，请参考 [项目README](../README.md) 或提交 Issue。


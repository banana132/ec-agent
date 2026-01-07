# POSPro 智能库存管理 Agent

基于LangChain构建的智能库存管理Agent，与POSPro电商系统集成，提供多仓库调货建议、补货预警和库存分析功能。

## 功能特性

- **智能调货建议**：分析各仓库库存分布和销售趋势，自动识别调货机会
- **补货预警**：监控库存水平，提前预警并提供补货建议
- **库存健康分析**：全面评估库存状态，识别过剩和不足
- **数据驱动决策**：基于历史销售数据进行需求预测
- **自然语言交互**：支持用户用自然语言查询库存状态

## 系统架构

```
Agent (Python/LangChain) <--HTTP API--> POSPro (Laravel) <--> MySQL
```

Agent通过RESTful API与POSPro系统集成，仅读取数据和提供建议，不直接修改数据库。

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp env-example.txt .env
# 编辑.env文件，填入实际配置
```

必需配置：
- `POSPRO_API_URL`: POSPro系统的API地址
- `POSPRO_API_TOKEN`: API认证令牌（Laravel Sanctum）
- `OPENAI_API_KEY`: OpenAI API密钥

### 3. 使用方式

#### 方式1：Web Chatbot界面（推荐）✨

启动API服务器：

```bash
# Linux/Mac
./scripts/start_server.sh

# Windows
scripts\start_server.bat

# 或直接运行
python -m src.api.main
```

然后在浏览器访问：`http://localhost:8001`

**界面特性**：
- 🎨 现代化深色玻璃态设计
- 💬 流畅的对话体验和动画效果
- 📊 精美的欢迎界面和功能介绍
- 🚀 智能快捷操作（低库存查询、调货建议等）
- 📱 完美支持桌面和移动端
- ✨ 实时打字指示器和状态显示

> 📖 详细设计说明请参考：[CHATBOT_UI_REDESIGN.md](./CHATBOT_UI_REDESIGN.md)

#### 方式2：命令行交互

```bash
python examples/interactive.py
```

#### 方式3：Python代码集成

```python
from src.agent.inventory_agent import InventoryAgent
from src.utils.config import load_config

# 加载配置
config = load_config()

# 初始化Agent
agent = InventoryAgent(
    laravel_api_url=config.POSPRO_API_URL,
    laravel_api_token=config.POSPRO_API_TOKEN,
    llm_model=config.LLM_MODEL
)

# 自然语言查询
result = agent.analyze("帮我看看仓库1的iPhone 15库存情况")
print(result["output"])

# 生成调货建议
transfers = agent.suggest_transfers(product_id=123)
print(transfers["output"])
```

#### 方式4：HTTP API调用

```bash
# 启动服务后，通过HTTP API调用
curl -X POST http://localhost:8001/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "查询库存不足的产品"}'
```

详见 [API集成指南](docs/API_INTEGRATION.md)

## 项目结构

```
ec-assistant/
├── src/
│   ├── agent/              # Agent核心
│   ├── tools/              # 工具集
│   ├── models/             # 数据模型
│   ├── services/           # 服务层
│   └── utils/              # 工具函数
├── tests/                  # 测试
├── examples/               # 示例代码
├── laravel_integration/    # Laravel集成文档
└── requirements.txt        # 依赖
```

## POSPro集成

Agent需要POSPro系统提供以下API端点。详见 `laravel_integration/api_endpoints.md`。

主要端点：
- `/api/agent/inventory/*` - 库存查询
- `/api/agent/transfers/*` - 调货相关
- `/api/agent/purchases/*` - 采购相关
- `/api/agent/analytics/*` - 数据分析

## 核心概念

### 调货建议

Agent分析各仓库的库存和销售速度，识别：
- **库存过剩仓库**：库存天数 > 30天
- **库存紧张仓库**：库存天数 < 7天

然后生成最优调货方案，优先考虑距离近、成本低的路线。

### 补货预警

根据以下规则触发补货预警：
- **Critical（紧急）**：预计<3天内缺货
- **High（高）**：3-7天内缺货
- **Medium（中等）**：7-14天内缺货
- **Low（低）**：>14天内缺货

### 需求预测

使用移动平均和趋势分析进行简单预测：
- 计算最近7天、14天、30天的平均销量
- 识别趋势（上升、稳定、下降）
- 预测未来N天的需求

## 安全性

- Agent仅读取数据，不修改数据库
- 所有建议需要人工审核
- 通过Laravel Sanctum进行API认证
- 支持权限控制

## 开发指南

### 添加新工具

1. 在 `src/tools/` 下创建工具函数
2. 使用 `@tool` 装饰器标注
3. 在 `InventoryAgent._init_tools()` 中注册

### 测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_agent.py

# 生成覆盖率报告
pytest --cov=src tests/
```

## 许可证

本项目为内部使用项目。

## 联系方式

如有问题，请联系开发团队。


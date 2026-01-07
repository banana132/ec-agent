# 架构设计文档

本文档描述POSPro智能库存管理Agent的系统架构。

## 系统架构图

```
┌─────────────────────────────────────────────────────────────┐
│                         用户层                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ 命令行界面    │  │  Web界面     │  │  API调用     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                    Agent核心层                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            InventoryAgent (主Agent类)                 │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐      │  │
│  │  │   Prompt   │  │   Memory   │  │ Executor   │      │  │
│  │  └────────────┘  └────────────┘  └────────────┘      │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                      工具层                                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │ 库存查询    │  │ 调货分析    │  │ 补货分析    │        │
│  │   工具      │  │   工具      │  │   工具      │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
│  ┌─────────────┐  ┌─────────────┐                          │
│  │ 数据分析    │  │ 分析引擎    │                          │
│  │   工具      │  │ (算法层)    │                          │
│  └─────────────┘  └─────────────┘                          │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                    服务层                                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           LaravelAPIClient (HTTP客户端)               │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐      │  │
│  │  │   重试     │  │   认证     │  │  错误处理  │      │  │
│  │  └────────────┘  └────────────┘  └────────────┘      │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/REST API
┌────────────────────────┴────────────────────────────────────┐
│                 POSPro Laravel 系统                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Agent API Controllers                    │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐      │  │
│  │  │ Inventory  │  │ Analytics  │  │ Transfer   │      │  │
│  │  └────────────┘  └────────────┘  └────────────┘      │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                Eloquent ORM                          │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                    MySQL数据库                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │ products    │  │ warehouses  │  │ sales       │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
│  ┌─────────────┐  ┌─────────────┐                          │
│  │ transfers   │  │ purchases   │                          │
│  └─────────────┘  └─────────────┘                          │
└─────────────────────────────────────────────────────────────┘
```

## 核心组件

### 1. Agent核心层

#### InventoryAgent

主Agent类，负责：
- 初始化LLM、工具和记忆
- 接收用户查询
- 编排工具调用
- 生成结构化输出

**关键特性:**
- 基于LangChain的ReAct模式
- 支持对话记忆
- 工具自动选择和组合
- 错误处理和重试

#### Prompt系统

设计精良的Prompt模板，包含：
- 角色定义
- 核心能力说明
- 业务规则
- 输出格式要求
- 示例

#### Memory管理

- ConversationBufferMemory：存储对话历史
- 支持清空和重置
- 避免上下文过长

### 2. 工具层

#### 库存查询工具 (inventory_tools.py)

- `get_warehouse_inventory`: 查询仓库库存
- `get_product_inventory_across_warehouses`: 跨仓库库存查询
- `get_low_stock_products`: 低库存产品
- `get_product_details`: 产品详情
- `get_warehouses`: 仓库列表

#### 调货分析工具 (transfer_tools.py)

- `get_transfer_history`: 调货历史
- `estimate_transfer_cost`: 成本估算

#### 补货分析工具 (restock_tools.py)

- `get_supplier_info`: 供应商信息
- `get_purchase_history`: 采购历史
- `get_suppliers`: 供应商列表

#### 数据分析工具 (analytics_tools.py)

- `get_sales_trend`: 销售趋势
- `get_sales_data`: 销售数据
- `analyze_inventory_health`: 库存健康度
- `compare_warehouse_performance`: 仓库对比

### 3. 分析引擎 (AnalysisEngine)

核心算法实现：

#### 调货优化算法

```python
def analyze_transfer_opportunities():
    1. 计算各仓库库存天数 = 当前库存 / 平均日销量
    2. 识别surplus仓库 (库存天数 > 30天)
    3. 识别shortage仓库 (库存天数 < 7天)
    4. 生成调货建议:
       - 调货数量 = min(源仓库可调出量, 目标仓库需求量)
       - 可调出量 = 当前库存 - 安全库存(14天)
       - 需求量 = 目标库存(14天) - 当前库存
    5. 按优先级排序
```

#### 补货需求分析

```python
def analyze_restock_needs():
    1. 对于每个产品和仓库:
       - 计算库存天数
       - 如果 < 14天 或 低于alert_quantity:
         - 确定紧急程度 (critical/high/medium/low)
         - 计算建议补货量 (补充到30天库存)
         - 估算成本
    2. 按紧急程度排序
```

#### 需求预测

```python
def predict_demand():
    1. 计算移动平均 (7天、14天、30天)
    2. 判断趋势:
       - 如果 7天均值 > 14天均值 * 1.1: increasing
       - 如果 7天均值 < 14天均值 * 0.9: decreasing
       - 否则: stable
    3. 基于趋势选择预测基准
    4. 预测未来需求 = 基准日销量 * 预测天数
```

### 4. 服务层

#### LaravelAPIClient

HTTP客户端，封装与POSPro的通信：

**特性:**
- 基于requests Session
- Bearer Token认证
- 自动重试 (tenacity)
- 统一错误处理
- 请求/响应日志

### 5. POSPro集成层

#### Agent API Controllers

专为Agent设计的控制器：
- `AgentInventoryController`: 库存查询
- `AgentAnalyticsController`: 数据分析
- `AgentProductController`: 产品信息
- `AgentTransferController`: 调货相关
- `AgentPurchaseController`: 采购相关
- `AgentGeneralController`: 通用查询

#### API认证

使用Laravel Sanctum进行Token认证：
```php
Route::middleware(['auth:sanctum'])->group(function () {
    // Agent API端点
});
```

## 数据流

### 典型调货建议流程

```
1. 用户 → Agent: "帮我看看哪些产品需要调货"

2. Agent → LLM: 理解用户意图

3. LLM → Agent: 需要调用以下工具:
   - get_low_stock_products()
   - get_product_inventory_across_warehouses()
   - get_sales_trend()

4. Agent → Tools → APIClient → POSPro:
   - GET /api/agent/inventory/low-stock
   - GET /api/agent/inventory/product/{id}
   - GET /api/agent/analytics/sales-trend

5. POSPro → MySQL: 查询数据

6. MySQL → POSPro → APIClient → Tools → Agent: 返回数据

7. Agent → AnalysisEngine: 分析数据，生成建议

8. AnalysisEngine → Agent: 返回TransferSuggestion列表

9. Agent → LLM: 将结构化数据转换为自然语言

10. LLM → Agent → 用户: "根据分析，以下产品需要调货..."
```

## 扩展性设计

### 添加新工具

1. 在相应的tools文件中定义新函数
2. 使用`@tool`装饰器
3. 在`InventoryAgent._init_tools()`中注册

```python
@tool
def new_tool(arg1: int, arg2: str) -> str:
    """工具描述"""
    # 实现逻辑
    return result
```

### 添加新分析算法

1. 在`AnalysisEngine`中添加新方法
2. 在工具中调用
3. 更新Prompt以包含新能力

### 添加新数据源

1. 扩展`LaravelAPIClient`
2. 添加新的API端点到POSPro
3. 创建对应的工具函数

## 性能优化

### 1. 缓存策略

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_cached_product_info(product_id):
    return api_client.get_product_details(product_id)
```

### 2. 批量处理

```python
def analyze_multiple_products(product_ids):
    # 批量查询而非逐个查询
    inventories = api_client.get_inventories_batch(product_ids)
    # 并行分析
    with ThreadPoolExecutor() as executor:
        results = executor.map(analyze_product, inventories)
    return results
```

### 3. 异步IO

```python
import asyncio
import aiohttp

async def async_analyze(query):
    async with aiohttp.ClientSession() as session:
        # 异步API调用
        pass
```

## 安全性

### 1. API认证

- 所有请求使用Bearer Token
- Token存储在环境变量
- 支持Token轮换

### 2. 输入验证

- Pydantic模型验证
- SQL注入防护（ORM）
- XSS防护（Blade模板）

### 3. 权限控制

- Agent使用专用账号
- 最小权限原则
- 审计日志

## 可靠性

### 1. 错误处理

```python
try:
    result = agent.analyze(query)
    if not result['success']:
        handle_error(result['error'])
except Exception as e:
    logger.error(f"Fatal error: {e}")
    raise
```

### 2. 重试机制

```python
@retry(stop=stop_after_attempt(3), 
       wait=wait_exponential(multiplier=1, min=1, max=10))
def api_call():
    # API调用
    pass
```

### 3. 降级策略

- API不可用时返回缓存数据
- LLM失败时使用规则引擎
- 数据不足时给出提示

## 监控和日志

### 日志级别

- DEBUG: 详细调试信息
- INFO: 一般信息
- WARNING: 警告信息
- ERROR: 错误信息

### 关键监控指标

- API响应时间
- Agent执行时间
- 工具调用次数
- 成功率/失败率
- LLM Token使用量

## 未来扩展方向

1. **多Agent协作**: 拆分为专门的调货Agent、补货Agent
2. **强化学习**: 根据历史反馈优化决策
3. **实时监控**: WebSocket推送实时库存变化
4. **移动端**: 开发移动App
5. **更复杂的算法**: 引入深度学习模型进行需求预测


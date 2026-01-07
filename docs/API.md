# API文档

POSPro智能库存管理Agent API参考文档。

## InventoryAgent类

主Agent类，提供智能库存管理能力。

### 初始化

```python
from src.agent.inventory_agent import InventoryAgent

agent = InventoryAgent(
    laravel_api_url="http://localhost:8000",
    laravel_api_token="your_api_token",
    llm_model="gpt-4",
    temperature=0,
    max_iterations=10,
    verbose=False
)
```

**参数:**
- `laravel_api_url` (str): Laravel API基础URL
- `laravel_api_token` (str): API认证令牌
- `llm_model` (str, optional): LLM模型名称，默认"gpt-4"
- `temperature` (float, optional): 温度参数，默认0
- `max_iterations` (int, optional): 最大迭代次数，默认10
- `verbose` (bool, optional): 是否启用详细日志，默认False

### 方法

#### analyze()

执行自由格式的分析任务。

```python
result = agent.analyze("帮我看看仓库1的iPhone 15库存情况")
```

**参数:**
- `query` (str): 用户查询

**返回:**
- `dict`: 包含以下键:
  - `success` (bool): 是否成功
  - `output` (str): 输出内容
  - `intermediate_steps` (list, optional): 中间步骤
  - `error` (str, optional): 错误信息

#### suggest_transfers()

生成调货建议。

```python
result = agent.suggest_transfers(product_id=123)
```

**参数:**
- `product_id` (int, optional): 产品ID，不填则分析所有产品

**返回:**
- `dict`: 调货建议结果

#### suggest_restocks()

生成补货建议。

```python
result = agent.suggest_restocks(warehouse_id=1)
```

**参数:**
- `warehouse_id` (int, optional): 仓库ID，不填则分析所有仓库

**返回:**
- `dict`: 补货建议结果

#### health_check()

库存健康检查。

```python
result = agent.health_check(warehouse_id=1)
```

**参数:**
- `warehouse_id` (int, optional): 仓库ID，不填则分析所有仓库

**返回:**
- `dict`: 健康检查报告

#### analyze_product()

分析特定产品。

```python
result = agent.analyze_product(product_id=123)
```

**参数:**
- `product_id` (int): 产品ID

**返回:**
- `dict`: 产品分析结果

#### compare_warehouses()

对比仓库表现。

```python
result = agent.compare_warehouses()
```

**返回:**
- `dict`: 仓库对比分析结果

#### clear_memory()

清空对话记忆。

```python
agent.clear_memory()
```

## LaravelAPIClient类

Laravel API客户端，封装与POSPro的HTTP通信。

### 初始化

```python
from src.services.laravel_api_client import LaravelAPIClient

client = LaravelAPIClient(
    base_url="http://localhost:8000",
    api_token="your_api_token"
)
```

### 主要方法

#### 库存查询

- `get_warehouse_inventory(warehouse_id, product_id=None)`: 获取仓库库存
- `get_product_inventory(product_id)`: 获取产品在各仓库的库存
- `get_low_stock_products(warehouse_id=None)`: 获取低库存产品

#### 产品信息

- `get_product_details(product_id)`: 获取产品详情
- `get_product_suppliers(product_id)`: 获取产品供应商

#### 调货相关

- `get_transfer_history(from_warehouse_id, to_warehouse_id, days)`: 获取调货历史
- `estimate_transfer_cost(from_warehouse_id, to_warehouse_id, product_id, qty)`: 估算调货成本

#### 采购相关

- `get_purchase_history(product_id, supplier_id, warehouse_id, days)`: 获取采购历史

#### 数据分析

- `get_sales_trend(product_id, warehouse_id, days)`: 获取销售趋势
- `get_sales_data(product_id, warehouse_id, days)`: 获取销售数据
- `get_inventory_health(warehouse_id)`: 获取库存健康度
- `get_warehouse_comparison()`: 获取仓库对比

#### 通用查询

- `get_warehouses(active_only)`: 获取仓库列表
- `get_suppliers()`: 获取供应商列表

## AnalysisEngine类

分析引擎，实现调货和补货的核心算法。

### 初始化

```python
from src.services.analysis_engine import AnalysisEngine

engine = AnalysisEngine(
    critical_days=3,
    high_priority_days=7,
    medium_priority_days=14,
    surplus_days=30
)
```

### 主要方法

#### calculate_days_of_stock()

计算库存天数。

```python
days = engine.calculate_days_of_stock(current_qty=100, avg_daily_sales=10)
# 返回: 10.0
```

#### analyze_transfer_opportunities()

分析调货机会。

```python
suggestions = engine.analyze_transfer_opportunities(inventories, sales_data)
```

**参数:**
- `inventories` (list): 库存数据列表
- `sales_data` (dict): 销售数据字典

**返回:**
- `list[TransferSuggestion]`: 调货建议列表

#### analyze_restock_needs()

分析补货需求。

```python
suggestions = engine.analyze_restock_needs(inventories, sales_data, suppliers)
```

**参数:**
- `inventories` (list): 库存数据列表
- `sales_data` (dict): 销售数据字典
- `suppliers` (dict, optional): 供应商信息字典

**返回:**
- `list[RestockSuggestion]`: 补货建议列表

#### predict_demand()

预测未来需求。

```python
forecast = engine.predict_demand(sales_history, forecast_days=14)
```

**参数:**
- `sales_history` (list): 历史销售数据
- `forecast_days` (int): 预测天数

**返回:**
- `dict`: 需求预测结果

## 数据模型

所有数据模型定义在 `src/models/schemas.py` 中。

### TransferSuggestion

调货建议模型。

**字段:**
- `product_id` (int): 产品ID
- `product_name` (str): 产品名称
- `from_warehouse_id` (int): 源仓库ID
- `to_warehouse_id` (int): 目标仓库ID
- `suggested_qty` (float): 建议调货数量
- `estimated_cost` (float): 估算成本
- `priority` (str): 优先级 (high/medium/low)
- `reason` (str): 理由

### RestockSuggestion

补货建议模型。

**字段:**
- `product_id` (int): 产品ID
- `product_name` (str): 产品名称
- `warehouse_id` (int): 仓库ID
- `current_qty` (float): 当前库存
- `suggested_restock_qty` (float): 建议补货量
- `days_until_stockout` (int): 预计缺货天数
- `urgency` (str): 紧急程度 (critical/high/medium/low)
- `estimated_cost` (float): 估算成本

更多模型详见源代码。

## 错误处理

所有API方法都会返回包含 `success` 字段的字典：

```python
result = agent.analyze("...")
if result['success']:
    print(result['output'])
else:
    print(f"错误: {result['error']}")
```

常见错误：
- **API连接失败**: 检查POSPro系统是否运行
- **认证失败**: 检查API Token是否有效
- **数据不足**: 确保数据库中有足够的历史数据
- **LLM错误**: 检查OpenAI API配置

## 最佳实践

1. **异常处理**: 始终检查 `result['success']`
2. **记忆管理**: 定期调用 `clear_memory()` 避免上下文过长
3. **日志记录**: 开发时启用 `verbose=True`
4. **API限流**: 避免短时间大量请求
5. **成本控制**: 使用低温度和较小的max_iterations

## 示例代码

完整示例请参考 `examples/` 目录：
- `demo.py` - 基本使用示例
- `scenarios.py` - 业务场景示例
- `interactive.py` - 交互式命令行界面


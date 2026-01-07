# 部署指南

本文档描述如何部署POSPro智能库存管理Agent。

## 系统要求

### 软件要求

- Python 3.9+
- pip
- Git
- POSPro Laravel系统（已部署）

### 硬件要求

- CPU: 2核+
- RAM: 4GB+
- 磁盘: 10GB+

## 安装步骤

### 1. 克隆代码

```bash
git clone <repository-url>
cd ec-assistant
```

### 2. 创建虚拟环境

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

复制环境变量模板：

```bash
cp env-example.txt .env
```

编辑 `.env` 文件，填入实际配置：

```bash
# POSPro API配置
POSPRO_API_URL=http://your-pospro-server:8000
POSPRO_API_TOKEN=your_generated_token

# LLM配置
OPENAI_API_KEY=your_openai_api_key
LLM_MODEL=gpt-4
LLM_TEMPERATURE=0

# Agent配置
MAX_ITERATIONS=10
ENABLE_VERBOSE=false

# 业务规则
CRITICAL_DAYS_THRESHOLD=3
HIGH_PRIORITY_DAYS_THRESHOLD=7
MEDIUM_PRIORITY_DAYS_THRESHOLD=14
```

### 5. 集成Laravel API

将Laravel控制器和路由添加到POSPro系统：

```bash
# 复制控制器
cp laravel_integration/*.php /path/to/pospro/app/Http/Controllers/

# 添加路由（手动编辑 routes/api.php）
```

详见 `laravel_integration/README.md`

### 6. 生成API Token

在POSPro系统中生成API Token：

```bash
php artisan tinker
>>> $user = User::find(1);
>>> $token = $user->createToken('agent-token')->plainTextToken;
>>> echo $token;
```

将生成的token填入 `.env` 的 `POSPRO_API_TOKEN`

### 7. 测试安装

```bash
python examples/demo.py
```

## 生产部署

### 使用Systemd（Linux）

创建服务文件 `/etc/systemd/system/ec-agent.service`:

```ini
[Unit]
Description=EC Assistant Agent
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/ec-assistant
Environment="PATH=/path/to/ec-assistant/venv/bin"
ExecStart=/path/to/ec-assistant/venv/bin/python examples/interactive.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable ec-agent
sudo systemctl start ec-agent
sudo systemctl status ec-agent
```

### 使用Docker

创建 `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1

CMD ["python", "examples/interactive.py"]
```

构建和运行：

```bash
docker build -t ec-assistant .
docker run -it --env-file .env ec-assistant
```

使用Docker Compose (`docker-compose.yml`):

```yaml
version: '3.8'
services:
  agent:
    build: .
    env_file: .env
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
```

运行：

```bash
docker-compose up -d
```

### 定时任务

设置每日自动生成报告（使用cron）：

```bash
# 编辑crontab
crontab -e

# 添加以下行
0 9 * * * cd /path/to/ec-assistant && venv/bin/python -c "from src.agent.inventory_agent import InventoryAgent; from src.utils.config import load_config; config = load_config(); agent = InventoryAgent(config.POSPRO_API_URL, config.POSPRO_API_TOKEN); result = agent.suggest_restocks(); print(result['output'])" > /var/log/ec-agent-daily.log 2>&1
```

或使用Python脚本 `scripts/daily_report.py`:

```python
from src.agent.inventory_agent import InventoryAgent
from src.utils.config import load_config
import smtplib
from email.mime.text import MIMEText

def send_email(subject, body):
    # 发送邮件逻辑
    pass

config = load_config()
agent = InventoryAgent(config.POSPRO_API_URL, config.POSPRO_API_TOKEN)

# 生成报告
restocks = agent.suggest_restocks()
transfers = agent.suggest_transfers()

# 发送邮件
send_email(
    "每日库存报告",
    f"补货建议:\n{restocks['output']}\n\n调货建议:\n{transfers['output']}"
)
```

## 监控和日志

### 日志配置

日志文件位置: `logs/agent_YYYY-MM-DD.log`

日志级别配置在 `src/utils/logger.py`

### 监控指标

建议监控：
- API响应时间
- Agent执行时间
- 错误率
- 成功率

使用监控工具（如Prometheus + Grafana）：

```python
# 在agent中添加metrics
from prometheus_client import Counter, Histogram

request_count = Counter('agent_requests_total', 'Total requests')
request_duration = Histogram('agent_request_duration_seconds', 'Request duration')

# 在方法中记录
@request_duration.time()
def analyze(self, query):
    request_count.inc()
    # ...
```

## 安全性

### 1. API Token安全

- 不要将token提交到代码仓库
- 定期轮换token
- 使用环境变量或密钥管理服务

### 2. 网络安全

- 使用HTTPS通信
- 配置防火墙规则
- 限制API访问来源IP

### 3. 权限控制

- Agent使用专用用户账号
- 最小权限原则
- 审计日志

## 备份和恢复

### 备份

```bash
# 备份配置
cp .env .env.backup

# 备份日志
tar -czf logs-backup-$(date +%Y%m%d).tar.gz logs/
```

### 恢复

```bash
# 恢复配置
cp .env.backup .env

# 恢复日志
tar -xzf logs-backup-YYYYMMDD.tar.gz
```

## 故障排除

### Agent无法连接到POSPro

检查：
1. POSPro是否运行
2. API URL是否正确
3. 网络连接是否正常
4. 防火墙规则

### API Token无效

检查：
1. Token是否过期
2. Token格式是否正确
3. 用户权限是否足够

### LLM调用失败

检查：
1. OpenAI API Key是否有效
2. 网络是否能访问OpenAI
3. 配额是否用完
4. 模型名称是否正确

### 性能问题

优化建议：
1. 减少max_iterations
2. 使用更快的LLM模型
3. 增加API缓存
4. 优化数据库查询

## 升级

### 升级流程

1. 备份当前版本
2. 拉取新代码
3. 安装新依赖
4. 运行测试
5. 重启服务

```bash
# 备份
cp -r ec-assistant ec-assistant-backup

# 升级
cd ec-assistant
git pull
pip install -r requirements.txt

# 测试
pytest

# 重启
sudo systemctl restart ec-agent
```

## 性能优化

### 1. 使用缓存

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_product_info(product_id):
    # ...
```

### 2. 异步处理

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

async def analyze_multiple_products(product_ids):
    with ThreadPoolExecutor() as executor:
        loop = asyncio.get_event_loop()
        tasks = [
            loop.run_in_executor(executor, agent.analyze_product, pid)
            for pid in product_ids
        ]
        results = await asyncio.gather(*tasks)
    return results
```

### 3. 数据库优化

在Laravel端优化查询：
- 添加适当的索引
- 使用Eager Loading
- 启用查询缓存

## 成本控制

### LLM成本

- 使用较小的模型（如gpt-3.5-turbo）
- 减少max_iterations
- 缓存常见查询结果
- 监控每日API调用量

### 基础设施成本

- 使用按需实例
- 合理配置资源
- 启用自动伸缩

## 合规性

- 数据隐私：遵守GDPR/CCPA
- 审计日志：记录所有操作
- 访问控制：实施RBAC
- 数据加密：传输和存储加密


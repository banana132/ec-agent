# API集成指南

本文档说明如何将POSPro库存管理Agent集成到电商产品中。

## 概述

Agent提供两种使用方式：
1. **Web Chatbot界面** - 在浏览器中直接使用
2. **RESTful API** - 通过HTTP API集成到其他系统

## 快速开始

### 启动服务

```bash
# 开发模式
python src/api/main.py

# 或使用uvicorn
uvicorn src.api.main:app --host 0.0.0.0 --port 8001 --reload
```

服务将在 `http://localhost:8001` 启动。

### 访问Web界面

打开浏览器访问：`http://localhost:8001`

### 查看API文档

- Swagger UI: `http://localhost:8001/docs`
- ReDoc: `http://localhost:8001/redoc`

## API端点

### 1. 聊天接口（通用）

**POST** `/api/chat`

最灵活的接口，支持任意自然语言查询。

**请求体:**
```json
{
  "message": "帮我看看仓库1的库存情况",
  "session_id": "optional_session_id"
}
```

**响应:**
```json
{
  "response": "根据查询，仓库1当前有...",
  "success": true,
  "session_id": "session_123",
  "error": null
}
```

**示例:**

```javascript
// JavaScript
const response = await fetch('http://localhost:8001/api/chat', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    message: '查询库存不足的产品'
  })
});
const data = await response.json();
console.log(data.response);
```

```python
# Python
import requests

response = requests.post('http://localhost:8001/api/chat', json={
    'message': '查询库存不足的产品'
})
data = response.json()
print(data['response'])
```

```php
// PHP
$ch = curl_init('http://localhost:8001/api/chat');
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_POST, true);
curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode([
    'message' => '查询库存不足的产品'
]));
curl_setopt($ch, CURLOPT_HTTPHEADER, [
    'Content-Type: application/json'
]);
$response = curl_exec($ch);
$data = json_decode($response, true);
echo $data['response'];
```

### 2. 调货建议

**POST** `/api/suggest/transfers`

生成调货建议。

**请求体:**
```json
{
  "product_id": 123  // 可选，不填则分析所有产品
}
```

**响应:**
```json
{
  "success": true,
  "output": "根据分析，以下产品需要调货：\n\n### 产品A\n- 从仓库1调往仓库2\n- 数量：50件\n...",
  "intermediate_steps": []
}
```

### 3. 补货建议

**POST** `/api/suggest/restocks`

生成补货建议。

**请求体:**
```json
{
  "warehouse_id": 1  // 可选，不填则分析所有仓库
}
```

**响应:**
```json
{
  "success": true,
  "output": "补货建议：\n\n### 紧急\n- 产品A，仓库1，建议补货100件...",
  "intermediate_steps": []
}
```

### 4. 库存健康检查

**POST** `/api/health-check`

检查库存健康状况。

**请求体:**
```json
{
  "warehouse_id": 1  // 可选
}
```

### 5. 产品分析

**POST** `/api/analyze/product`

分析特定产品。

**请求体:**
```json
{
  "product_id": 123
}
```

### 6. 仓库对比

**GET** `/api/compare/warehouses`

对比所有仓库的表现。

### 7. 清空会话

**DELETE** `/api/session/{session_id}`

清空特定会话的对话记忆。

## WebSocket实时通信

对于需要实时交互的场景，可以使用WebSocket。

**连接地址:** `ws://localhost:8001/ws/{client_id}`

### JavaScript示例

```javascript
const clientId = 'client_' + Math.random().toString(36).substr(2, 9);
const ws = new WebSocket(`ws://localhost:8001/ws/${clientId}`);

ws.onopen = () => {
  console.log('Connected');
  
  // 发送消息
  ws.send(JSON.stringify({
    message: '帮我看看库存情况'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  if (data.type === 'thinking') {
    console.log('Agent正在思考...');
  } else if (data.type === 'response') {
    console.log('Agent:', data.message);
  } else if (data.type === 'error') {
    console.error('Error:', data.message);
  }
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};

ws.onclose = () => {
  console.log('Disconnected');
};
```

## 集成到电商系统

### 场景1：在商品管理页面添加库存分析按钮

```javascript
// 在商品详情页
async function analyzeProduct(productId) {
  const response = await fetch('http://localhost:8001/api/analyze/product', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ product_id: productId })
  });
  
  const data = await response.json();
  
  if (data.success) {
    // 显示分析结果
    showModal(data.output);
  }
}
```

### 场景2：每日自动生成报告

```python
# 定时任务脚本
import requests
from datetime import datetime

def generate_daily_report():
    # 生成调货建议
    transfers = requests.post('http://localhost:8001/api/suggest/transfers').json()
    
    # 生成补货建议
    restocks = requests.post('http://localhost:8001/api/suggest/restocks').json()
    
    # 保存或发送报告
    report = f"""
    每日库存报告 - {datetime.now().strftime('%Y-%m-%d')}
    
    调货建议：
    {transfers['output']}
    
    补货建议：
    {restocks['output']}
    """
    
    # 发送邮件或保存到数据库
    send_email(report)

# 在cron中每天运行
```

### 场景3：集成到管理后台

```vue
<!-- Vue.js组件示例 -->
<template>
  <div class="inventory-assistant">
    <h2>库存助手</h2>
    
    <div class="chat-container">
      <div v-for="msg in messages" :key="msg.id" :class="['message', msg.type]">
        {{ msg.text }}
      </div>
    </div>
    
    <div class="input-area">
      <input v-model="userInput" @keyup.enter="sendMessage" placeholder="输入问题...">
      <button @click="sendMessage">发送</button>
    </div>
    
    <div class="quick-actions">
      <button @click="quickAction('transfers')">调货建议</button>
      <button @click="quickAction('restocks')">补货建议</button>
      <button @click="quickAction('health')">健康检查</button>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      userInput: '',
      messages: [],
      ws: null
    }
  },
  
  mounted() {
    this.connectWebSocket();
  },
  
  methods: {
    connectWebSocket() {
      const clientId = 'vue_' + Date.now();
      this.ws = new WebSocket(`ws://localhost:8001/ws/${clientId}`);
      
      this.ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        if (data.type === 'response') {
          this.messages.push({
            id: Date.now(),
            type: 'agent',
            text: data.message
          });
        }
      };
    },
    
    async sendMessage() {
      if (!this.userInput.trim()) return;
      
      this.messages.push({
        id: Date.now(),
        type: 'user',
        text: this.userInput
      });
      
      if (this.ws && this.ws.readyState === WebSocket.OPEN) {
        this.ws.send(JSON.stringify({ message: this.userInput }));
      }
      
      this.userInput = '';
    },
    
    async quickAction(action) {
      let endpoint = '';
      if (action === 'transfers') endpoint = '/api/suggest/transfers';
      else if (action === 'restocks') endpoint = '/api/suggest/restocks';
      else if (action === 'health') endpoint = '/api/health-check';
      
      const response = await fetch(`http://localhost:8001${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({})
      });
      
      const data = await response.json();
      this.messages.push({
        id: Date.now(),
        type: 'agent',
        text: data.output
      });
    }
  }
}
</script>
```

### 场景4：React集成

```jsx
// React Hook示例
import { useState, useEffect, useCallback } from 'react';

function useInventoryAgent(apiUrl = 'http://localhost:8001') {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [ws, setWs] = useState(null);

  // 初始化WebSocket
  useEffect(() => {
    const clientId = 'react_' + Date.now();
    const websocket = new WebSocket(`ws://localhost:8001/ws/${clientId}`);
    
    websocket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'response') {
        setMessages(prev => [...prev, {
          type: 'agent',
          text: data.message,
          timestamp: new Date()
        }]);
        setLoading(false);
      }
    };
    
    setWs(websocket);
    
    return () => websocket.close();
  }, []);

  // 发送消息
  const sendMessage = useCallback((message) => {
    setMessages(prev => [...prev, {
      type: 'user',
      text: message,
      timestamp: new Date()
    }]);
    
    setLoading(true);
    
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ message }));
    } else {
      // 降级到HTTP
      fetch(`${apiUrl}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message })
      })
      .then(res => res.json())
      .then(data => {
        setMessages(prev => [...prev, {
          type: 'agent',
          text: data.response,
          timestamp: new Date()
        }]);
        setLoading(false);
      });
    }
  }, [ws, apiUrl]);

  return { messages, loading, sendMessage };
}

// 使用
function InventoryAssistant() {
  const { messages, loading, sendMessage } = useInventoryAgent();
  const [input, setInput] = useState('');

  return (
    <div>
      <div className="messages">
        {messages.map((msg, i) => (
          <div key={i} className={msg.type}>
            {msg.text}
          </div>
        ))}
        {loading && <div className="loading">思考中...</div>}
      </div>
      
      <input
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyPress={(e) => {
          if (e.key === 'Enter') {
            sendMessage(input);
            setInput('');
          }
        }}
      />
    </div>
  );
}
```

## API认证（生产环境）

生产环境应该启用API Key认证：

```python
# 在请求头中添加API Key
headers = {
    'X-API-Key': 'your_secret_api_key',
    'Content-Type': 'application/json'
}

response = requests.post(
    'http://localhost:8001/api/chat',
    headers=headers,
    json={'message': '查询库存'}
)
```

配置API Key：

```bash
# .env
API_KEY=your_secret_api_key_here
```

## 错误处理

所有API都返回统一格式：

```json
{
  "success": true/false,
  "output": "结果内容",  // 成功时
  "error": "错误信息"    // 失败时
}
```

建议的错误处理模式：

```javascript
async function callAgent(message) {
  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message })
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const data = await response.json();
    
    if (!data.success) {
      throw new Error(data.error || 'Unknown error');
    }
    
    return data.output;
  } catch (error) {
    console.error('Agent error:', error);
    return '抱歉，服务暂时不可用。请稍后重试。';
  }
}
```

## 性能优化

### 1. 使用WebSocket减少延迟

WebSocket适合频繁交互的场景，可以减少HTTP握手开销。

### 2. 缓存常见查询

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_cached_response(query):
    return agent.analyze(query)
```

### 3. 异步处理

```javascript
// 异步批量处理
async function analyzeBatch(productIds) {
  const promises = productIds.map(id =>
    fetch('/api/analyze/product', {
      method: 'POST',
      body: JSON.stringify({ product_id: id })
    })
  );
  
  return await Promise.all(promises);
}
```

## 部署建议

### Docker部署

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8001"]
```

### Nginx反向代理

```nginx
upstream agent_api {
    server localhost:8001;
}

server {
    listen 80;
    server_name agent.yourdomain.com;

    location / {
        proxy_pass http://agent_api;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

## 监控和日志

建议监控以下指标：
- API响应时间
- 成功率
- WebSocket连接数
- Agent执行时间

查看日志：
```bash
tail -f logs/agent_YYYY-MM-DD.log
```

## 支持和反馈

如有问题或建议，请联系开发团队。


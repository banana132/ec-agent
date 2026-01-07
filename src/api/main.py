"""FastAPI主应用

提供Web API服务和WebSocket支持
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager
import uvicorn
import asyncio
from loguru import logger
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.agent.inventory_agent import InventoryAgent
from src.utils.config import load_config
from src.utils.logger import setup_logger


# 全局Agent实例
agent_instance: Optional[InventoryAgent] = None


# ==================== 生命周期管理 ====================

@asynccontextmanager
async def lifespan(app_instance: FastAPI):
    """应用生命周期管理"""
    global agent_instance
    
    # 启动时初始化
    try:
        logger.info("正在初始化Agent...")
        config = load_config()
        setup_logger(verbose=config.ENABLE_VERBOSE)
        
        # 根据配置选择数据源
        if config.DATA_SOURCE.lower() == "database":
            # 使用数据库直连
            db_config = {
                'host': config.DB_HOST,
                'port': config.DB_PORT,
                'database': config.DB_DATABASE,
                'user': config.DB_USER,
                'password': config.DB_PASSWORD
            }
            agent_instance = InventoryAgent(
                data_source="database",
                db_config=db_config,
                llm_model=config.LLM_MODEL,
                temperature=config.LLM_TEMPERATURE,
                top_p=config.LLM_TOP_P,
                llm_base_url=config.LLM_BASE_URL,
                max_iterations=config.MAX_ITERATIONS,
                verbose=False
            )
        else:
            # 使用 API 方式（默认）
            agent_instance = InventoryAgent(
                laravel_api_url=config.POSPRO_API_URL,
                laravel_api_token=config.POSPRO_API_TOKEN,
                data_source="api",
                llm_model=config.LLM_MODEL,
                temperature=config.LLM_TEMPERATURE,
                top_p=config.LLM_TOP_P,
                llm_base_url=config.LLM_BASE_URL,
                max_iterations=config.MAX_ITERATIONS,
                verbose=False
            )
        
        logger.info("Agent初始化完成")
    except Exception as e:
        logger.error(f"Agent初始化失败: {e}", exc_info=True)
        # 即使初始化失败也继续启动，返回503错误
    
    yield
    
    # 关闭时清理
    if agent_instance:
        agent_instance.clear_memory()
        agent_instance = None
    logger.info("Agent已关闭")


# 初始化FastAPI应用
app = FastAPI(
    title="POSPro智能库存管理Agent API",
    description="为电商系统提供智能库存管理服务",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该设置具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件服务（Web界面）
static_dir = os.path.join(os.path.dirname(__file__), "../../web/static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


# ==================== 数据模型 ====================

class ChatMessage(BaseModel):
    """聊天消息"""
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    """聊天响应"""
    response: str
    success: bool
    session_id: Optional[str] = None
    error: Optional[str] = None


class TransferRequest(BaseModel):
    """调货请求"""
    product_id: Optional[int] = None


class RestockRequest(BaseModel):
    """补货请求"""
    warehouse_id: Optional[int] = None


class HealthCheckRequest(BaseModel):
    """健康检查请求"""
    warehouse_id: Optional[int] = None


class ProductAnalysisRequest(BaseModel):
    """产品分析请求"""
    product_id: int


# ==================== 依赖注入 ====================

async def get_agent() -> InventoryAgent:
    """获取Agent实例"""
    if agent_instance is None:
        raise HTTPException(status_code=503, detail="Agent未初始化")
    return agent_instance


def verify_api_key(x_api_key: str = Header(None)) -> bool:
    """验证API密钥（生产环境使用）"""
    # 这里应该从配置或数据库中验证API Key
    # 暂时简化处理
    if x_api_key is None:
        return True  # 开发模式下允许无key访问
    
    # 生产环境应该验证key
    # if x_api_key != os.getenv("API_KEY"):
    #     raise HTTPException(status_code=403, detail="无效的API Key")
    return True


# ==================== Web界面 ====================

@app.get("/", response_class=HTMLResponse)
async def web_interface():
    """Web聊天界面"""
    html_file = os.path.join(os.path.dirname(__file__), "../../web/index.html")
    if os.path.exists(html_file):
        with open(html_file, 'r', encoding='utf-8') as f:
            return f.read()
    else:
        return """
        <!DOCTYPE html>
        <html>
        <head>
            <title>POSPro库存管理Agent</title>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <style>
                body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
                h1 { color: #333; }
                p { color: #666; line-height: 1.6; }
                .link { color: #007bff; text-decoration: none; }
                .link:hover { text-decoration: underline; }
            </style>
        </head>
        <body>
            <h1>POSPro智能库存管理Agent</h1>
            <p>Web界面尚未部署。请访问：</p>
            <ul>
                <li><a href="/docs" class="link">API文档</a></li>
                <li><a href="/redoc" class="link">ReDoc文档</a></li>
            </ul>
        </body>
        </html>
        """


# ==================== API端点 ====================

@app.post("/api/chat", response_model=ChatResponse)
async def chat(
    message: ChatMessage,
    agent: InventoryAgent = Depends(get_agent),
    _: bool = Depends(verify_api_key)
):
    """聊天接口
    
    通用的自然语言交互接口，支持任意查询
    """
    try:
        result = agent.analyze(message.message)
        return ChatResponse(
            response=result['output'] if result['success'] else result.get('error', '未知错误'),
            success=result['success'],
            session_id=message.session_id,
            error=result.get('error') if not result['success'] else None
        )
    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        return ChatResponse(
            response="",
            success=False,
            error=str(e)
        )


@app.post("/api/suggest/transfers")
async def suggest_transfers(
    request: TransferRequest,
    agent: InventoryAgent = Depends(get_agent),
    _: bool = Depends(verify_api_key)
):
    """生成调货建议"""
    try:
        result = agent.suggest_transfers(request.product_id)
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Transfer suggestion error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/suggest/restocks")
async def suggest_restocks(
    request: RestockRequest,
    agent: InventoryAgent = Depends(get_agent),
    _: bool = Depends(verify_api_key)
):
    """生成补货建议"""
    try:
        result = agent.suggest_restocks(request.warehouse_id)
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Restock suggestion error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/health-check")
async def health_check(
    request: HealthCheckRequest,
    agent: InventoryAgent = Depends(get_agent),
    _: bool = Depends(verify_api_key)
):
    """库存健康检查"""
    try:
        result = agent.health_check(request.warehouse_id)
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Health check error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analyze/product")
async def analyze_product(
    request: ProductAnalysisRequest,
    agent: InventoryAgent = Depends(get_agent),
    _: bool = Depends(verify_api_key)
):
    """分析特定产品"""
    try:
        result = agent.analyze_product(request.product_id)
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Product analysis error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/compare/warehouses")
async def compare_warehouses(
    agent: InventoryAgent = Depends(get_agent),
    _: bool = Depends(verify_api_key)
):
    """对比仓库表现"""
    try:
        result = agent.compare_warehouses()
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Warehouse comparison error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/session/{session_id}")
async def clear_session(
    session_id: str,
    agent: InventoryAgent = Depends(get_agent),
    _: bool = Depends(verify_api_key)
):
    """清空会话记忆"""
    try:
        agent.clear_memory()
        return {"success": True, "message": "会话已清空"}
    except Exception as e:
        logger.error(f"Clear session error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ==================== WebSocket端点 ====================

class ConnectionManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"Client {client_id} connected")
    
    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info(f"Client {client_id} disconnected")
    
    async def send_message(self, message: dict, client_id: str):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(message)


manager = ConnectionManager()


@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """WebSocket聊天端点"""
    await manager.connect(websocket, client_id)
    
    try:
        while True:
            # 接收消息
            data = await websocket.receive_json()
            message = data.get('message', '')
            
            if not message:
                continue
            
            logger.info(f"Received from {client_id}: {message}")
            
            # 发送"正在思考"状态
            await manager.send_message({
                'type': 'thinking',
                'message': '正在分析...'
            }, client_id)
            
            try:
                # 调用Agent
                if agent_instance:
                    result = agent_instance.analyze(message)
                    
                    # 发送响应
                    await manager.send_message({
                        'type': 'response',
                        'message': result['output'] if result['success'] else result.get('error', '未知错误'),
                        'success': result['success']
                    }, client_id)
                else:
                    await manager.send_message({
                        'type': 'error',
                        'message': 'Agent未初始化'
                    }, client_id)
            
            except Exception as e:
                logger.error(f"Agent error: {e}", exc_info=True)
                await manager.send_message({
                    'type': 'error',
                    'message': str(e)
                }, client_id)
    
    except WebSocketDisconnect:
        manager.disconnect(client_id)
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        manager.disconnect(client_id)


# ==================== 健康检查 ====================

@app.get("/health")
async def health():
    """健康检查端点"""
    return {
        "status": "healthy",
        "agent_initialized": agent_instance is not None
    }


# ==================== 主函数 ====================

def main():
    """运行服务器"""
    uvicorn.run(
        "src.api.main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    main()

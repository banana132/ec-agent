"""POSPro智能库存管理Agent核心实现"""

import os
from langchain_classic.agents import initialize_agent, AgentType
from langchain_classic.memory import ConversationBufferMemory
from langchain_openai import ChatOpenAI
from typing import List, Dict, Any, Optional
from loguru import logger

from .prompts import SYSTEM_PROMPT
from ..tools import inventory_tools, transfer_tools, restock_tools, analytics_tools
from ..services.laravel_api_client import LaravelAPIClient
from ..services.database_client import DatabaseClient
from ..services.analysis_engine import AnalysisEngine


class InventoryAgent:
    """POSPro智能库存管理Agent
    
    整合LangChain Agent、工具集和分析引擎，提供智能库存管理能力
    """
    
    def __init__(
        self,
        laravel_api_url: str = None,
        laravel_api_token: str = None,
        data_source: str = "api",
        db_config: Optional[Dict[str, Any]] = None,
        llm_model: str = "gpt-4",
        temperature: float = 0,
        top_p: Optional[float] = None,
        llm_base_url: Optional[str] = None,
        max_iterations: int = 10,
        verbose: bool = False
    ):
        """初始化Agent
        
        Args:
            laravel_api_url: Laravel API基础URL（data_source=api时必需）
            laravel_api_token: API认证令牌（data_source=api时必需）
            data_source: 数据源类型，'api' 或 'database'
            db_config: 数据库配置（data_source=database时必需）
                       包含: host, port, database, user, password
            llm_model: LLM模型名称
            temperature: 温度参数（控制随机性，0-2，默认0）
            top_p: 核采样参数（控制多样性，0-1，默认None使用模型默认值）
            llm_base_url: LLM API代理地址（可选，如 http://proxy.example.com/llmproxy）
            max_iterations: 最大迭代次数
            verbose: 是否启用详细日志
        """
        logger.info(f"初始化InventoryAgent (数据源: {data_source})...")
        
        # 初始化数据客户端
        self.data_source = data_source.lower()
        
        if self.data_source == "api":
            if not laravel_api_url or not laravel_api_token:
                raise ValueError("使用API数据源时，必须提供 laravel_api_url 和 laravel_api_token")
            self.data_client = LaravelAPIClient(laravel_api_url, laravel_api_token)
        elif self.data_source == "database":
            if not db_config:
                raise ValueError("使用数据库数据源时，必须提供 db_config")
            self.data_client = DatabaseClient(**db_config)
        else:
            raise ValueError(f"不支持的数据源类型: {data_source}，请使用 'api' 或 'database'")
        
        # 初始化分析引擎
        self.analysis_engine = AnalysisEngine()
        
        # 设置工具的全局客户端实例
        inventory_tools.set_data_client(self.data_client)
        transfer_tools.set_data_client(self.data_client)
        transfer_tools.set_analysis_engine(self.analysis_engine)
        restock_tools.set_data_client(self.data_client)
        analytics_tools.set_data_client(self.data_client)
        
        # 初始化LLM
        llm_kwargs = {
            "model": llm_model,
            "temperature": temperature
        }
        # top_p 可以直接作为参数传递（如果不为None）
        if top_p is not None:
            llm_kwargs["top_p"] = top_p
        # 如果指定了代理URL，使用自定义的base_url
        if llm_base_url:
            llm_kwargs["base_url"] = llm_base_url
        
        self.llm = ChatOpenAI(**llm_kwargs)
        
        # 日志输出
        log_parts = [f"model={llm_model}", f"temperature={temperature}"]
        if top_p is not None:
            log_parts.append(f"top_p={top_p}")
        if llm_base_url:
            log_parts.append(f"base_url={llm_base_url}")
        logger.info(f"LLM初始化完成: {', '.join(log_parts)}")
        
        # 初始化工具
        self.tools = self._init_tools()
        logger.info(f"工具初始化完成，共{len(self.tools)}个工具")
        
        # 初始化记忆
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        # 创建Agent（使用STRUCTURED_CHAT类型，支持多参数工具）
        self.executor = initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION,
            verbose=verbose,
            max_iterations=max_iterations,
            memory=self.memory,
            handle_parsing_errors=True,
            agent_kwargs={
                "prefix": SYSTEM_PROMPT,
                "format_instructions": "使用JSON格式调用工具。",
            }
        )
        
        logger.info("InventoryAgent初始化完成")
    
    def _init_tools(self) -> List:
        """初始化工具列表
        
        Returns:
            工具列表
        """
        tools = [
            # 库存查询工具
            inventory_tools.get_warehouse_inventory,
            inventory_tools.get_product_inventory_across_warehouses,
            inventory_tools.get_low_stock_products,
            inventory_tools.get_product_details,
            inventory_tools.get_warehouses,
            
            # 调货工具
            transfer_tools.get_transfer_history,
            transfer_tools.estimate_transfer_cost,
            
            # 补货工具
            restock_tools.get_supplier_info,
            restock_tools.get_purchase_history,
            restock_tools.get_suppliers,
            
            # 数据分析工具
            analytics_tools.get_sales_trend,
            analytics_tools.get_sales_data,
            analytics_tools.analyze_inventory_health,
            analytics_tools.compare_warehouse_performance,
        ]
        return tools
    
    def analyze(self, query: str) -> Dict[str, Any]:
        """执行分析任务
        
        Args:
            query: 用户查询
            
        Returns:
            分析结果字典，包含:
                - success: 是否成功
                - output: 输出内容
                - intermediate_steps: 中间步骤（可选）
                - error: 错误信息（如果失败）
        """
        try:
            logger.info(f"执行分析任务: {query}")
            result = self.executor.invoke({"input": query})
            logger.info("分析任务完成")
            return {
                "success": True,
                "output": result.get("output", result.get("result", "")),
                "intermediate_steps": result.get("intermediate_steps", [])
            }
        except Exception as e:
            logger.error(f"Agent执行出错: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "output": ""
            }
    
    def suggest_transfers(self, product_id: Optional[int] = None) -> Dict[str, Any]:
        """生成调货建议
        
        Args:
            product_id: 产品ID（可选，不填则分析所有产品）
            
        Returns:
            调货建议结果
        """
        if product_id:
            query = f"请分析产品ID {product_id} 的调货机会，生成详细的调货建议"
        else:
            query = "请分析当前需要调货的产品，生成调货建议，优先处理紧急情况"
        
        logger.info(f"生成调货建议: product_id={product_id}")
        return self.analyze(query)
    
    def suggest_restocks(self, warehouse_id: Optional[int] = None) -> Dict[str, Any]:
        """生成补货建议
        
        Args:
            warehouse_id: 仓库ID（可选，不填则分析所有仓库）
            
        Returns:
            补货建议结果
        """
        if warehouse_id:
            query = f"请检查仓库ID {warehouse_id} 的库存，生成补货建议"
        else:
            query = "请检查所有仓库的库存，生成补货建议，优先处理紧急缺货情况"
        
        logger.info(f"生成补货建议: warehouse_id={warehouse_id}")
        return self.analyze(query)
    
    def health_check(self, warehouse_id: Optional[int] = None) -> Dict[str, Any]:
        """库存健康检查
        
        Args:
            warehouse_id: 仓库ID（可选，不填则分析所有仓库）
            
        Returns:
            健康检查报告
        """
        if warehouse_id:
            query = f"请分析仓库ID {warehouse_id} 的库存健康状况，包括缺货率、库存周转等指标"
        else:
            query = "请分析所有仓库的库存健康状况，识别存在问题的产品和仓库"
        
        logger.info(f"库存健康检查: warehouse_id={warehouse_id}")
        return self.analyze(query)
    
    def analyze_product(self, product_id: int) -> Dict[str, Any]:
        """分析特定产品
        
        Args:
            product_id: 产品ID
            
        Returns:
            产品分析结果
        """
        query = f"请全面分析产品ID {product_id} 的情况，包括各仓库库存分布、销售趋势、是否需要调货或补货"
        logger.info(f"分析产品: product_id={product_id}")
        return self.analyze(query)
    
    def compare_warehouses(self) -> Dict[str, Any]:
        """对比仓库表现
        
        Returns:
            仓库对比分析结果
        """
        query = "请对比所有仓库的表现，包括销售额、缺货率、库存周转率等指标，识别表现好的和需要改进的仓库"
        logger.info("对比仓库表现")
        return self.analyze(query)
    
    def clear_memory(self):
        """清空对话记忆"""
        self.memory.clear()
        logger.info("对话记忆已清空")

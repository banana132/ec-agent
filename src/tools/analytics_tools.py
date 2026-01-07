"""数据分析工具集

提供销售趋势分析、需求预测等分析工具
"""

from langchain.tools import tool
from typing import Optional
from loguru import logger

# 全局数据客户端实例
_data_client = None


def set_api_client(client):
    """设置全局API客户端实例（兼容旧代码）"""
    global _data_client
    _data_client = client


def set_data_client(client):
    """设置全局数据客户端实例"""
    global _data_client
    _data_client = client


@tool
def get_sales_trend(product_id: int, warehouse_id: Optional[int] = None, days: int = 30) -> str:
    """分析产品的销售趋势
    
    分析指定产品在过去N天的销售情况，包括总销量、日均销量、增长率和趋势判断。
    
    Args:
        product_id: 产品ID
        warehouse_id: 仓库ID（可选，不填则分析所有仓库）
        days: 分析天数（默认30天）
        
    Returns:
        销售趋势分析结果（JSON字符串）
    """
    try:
        logger.info(f"分析销售趋势: product_id={product_id}, warehouse_id={warehouse_id}, days={days}")
        result = _data_client.get_sales_trend(product_id, warehouse_id, days)
        return str(result)
    except Exception as e:
        logger.error(f"分析销售趋势失败: {e}")
        return f"错误: {str(e)}"


@tool
def get_sales_data(product_id: int, warehouse_id: Optional[int] = None, days: int = 30) -> str:
    """获取产品的销售数据明细
    
    获取指定产品的历史销售数据，用于更详细的分析。
    
    Args:
        product_id: 产品ID
        warehouse_id: 仓库ID（可选）
        days: 查询天数（默认30天）
        
    Returns:
        销售数据列表（JSON字符串）
    """
    try:
        logger.info(f"获取销售数据: product_id={product_id}, warehouse_id={warehouse_id}, days={days}")
        result = _data_client.get_sales_data(product_id, warehouse_id, days=days)
        return str(result)
    except Exception as e:
        logger.error(f"获取销售数据失败: {e}")
        return f"错误: {str(e)}"


@tool
def analyze_inventory_health(warehouse_id: Optional[int] = None) -> str:
    """分析库存健康度
    
    评估库存整体健康状况，包括：
    - 缺货产品数量
    - 库存不足产品数量
    - 库存过剩产品数量
    - 平均库存天数
    - 库存健康评分
    
    Args:
        warehouse_id: 仓库ID（可选，不填则分析所有仓库）
        
    Returns:
        库存健康度报告（JSON字符串）
    """
    try:
        logger.info(f"分析库存健康度: warehouse_id={warehouse_id}")
        result = _data_client.get_inventory_health(warehouse_id)
        return str(result)
    except Exception as e:
        logger.error(f"分析库存健康度失败: {e}")
        return f"错误: {str(e)}"


@tool
def compare_warehouse_performance() -> str:
    """对比各仓库的表现
    
    对比所有仓库的关键指标：
    - 销售额
    - 缺货率
    - 库存周转率
    - 调货频率
    
    Returns:
        仓库对比分析报告（JSON字符串）
    """
    try:
        logger.info("对比仓库表现")
        result = _data_client.get_warehouse_comparison()
        return str(result)
    except Exception as e:
        logger.error(f"对比仓库表现失败: {e}")
        return f"错误: {str(e)}"


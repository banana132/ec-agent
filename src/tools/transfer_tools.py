"""调货分析工具集

提供调货相关的分析和查询工具
"""

from langchain.tools import tool
from typing import Optional
from loguru import logger

# 全局数据客户端和分析引擎实例
_data_client = None
_analysis_engine = None


def set_api_client(client):
    """设置全局API客户端实例（兼容旧代码）"""
    global _data_client
    _data_client = client


def set_data_client(client):
    """设置全局数据客户端实例"""
    global _data_client
    _data_client = client


def set_analysis_engine(engine):
    """设置全局分析引擎实例"""
    global _analysis_engine
    _analysis_engine = engine


@tool
def get_transfer_history(
    from_warehouse_id: Optional[int] = None,
    to_warehouse_id: Optional[int] = None,
    days: int = 30
) -> str:
    """获取历史调货记录
    
    Args:
        from_warehouse_id: 源仓库ID（可选）
        to_warehouse_id: 目标仓库ID（可选）
        days: 查询天数（默认30天）
        
    Returns:
        调货记录列表（JSON字符串）
    """
    try:
        logger.info(f"查询调货历史: from={from_warehouse_id}, to={to_warehouse_id}, days={days}")
        result = _data_client.get_transfer_history(from_warehouse_id, to_warehouse_id, days)
        return str(result)
    except Exception as e:
        logger.error(f"查询调货历史失败: {e}")
        return f"错误: {str(e)}"


@tool
def estimate_transfer_cost(
    from_warehouse_id: int,
    to_warehouse_id: int,
    product_id: int,
    qty: float
) -> str:
    """估算调货成本
    
    估算从一个仓库向另一个仓库调货的成本，包括产品成本和运输成本。
    
    Args:
        from_warehouse_id: 源仓库ID
        to_warehouse_id: 目标仓库ID
        product_id: 产品ID
        qty: 调货数量
        
    Returns:
        成本估算信息（JSON字符串）
    """
    try:
        logger.info(f"估算调货成本: from={from_warehouse_id}, to={to_warehouse_id}, product={product_id}, qty={qty}")
        result = _data_client.estimate_transfer_cost(from_warehouse_id, to_warehouse_id, product_id, qty)
        return str(result)
    except Exception as e:
        logger.error(f"估算调货成本失败: {e}")
        return f"错误: {str(e)}"


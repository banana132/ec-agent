"""补货分析工具集

提供补货相关的分析和查询工具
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
def get_supplier_info(product_id: int) -> str:
    """获取产品的供应商信息
    
    Args:
        product_id: 产品ID
        
    Returns:
        供应商信息（JSON字符串），包括ID、名称、联系方式、供货周期等
    """
    try:
        logger.info(f"查询供应商信息: product_id={product_id}")
        result = _data_client.get_product_suppliers(product_id)
        return str(result)
    except Exception as e:
        logger.error(f"查询供应商信息失败: {e}")
        return f"错误: {str(e)}"


@tool
def get_purchase_history(
    product_id: Optional[int] = None,
    supplier_id: Optional[int] = None,
    warehouse_id: Optional[int] = None,
    days: int = 90
) -> str:
    """获取历史采购记录
    
    Args:
        product_id: 产品ID（可选）
        supplier_id: 供应商ID（可选）
        warehouse_id: 仓库ID（可选）
        days: 查询天数（默认90天）
        
    Returns:
        采购记录列表（JSON字符串）
    """
    try:
        logger.info(f"查询采购历史: product={product_id}, supplier={supplier_id}, warehouse={warehouse_id}, days={days}")
        result = _data_client.get_purchase_history(product_id, supplier_id, warehouse_id, days)
        return str(result)
    except Exception as e:
        logger.error(f"查询采购历史失败: {e}")
        return f"错误: {str(e)}"


@tool
def get_suppliers() -> str:
    """获取所有供应商列表
    
    Returns:
        供应商列表（JSON字符串）
    """
    try:
        logger.info("查询供应商列表")
        result = _data_client.get_suppliers()
        return str(result)
    except Exception as e:
        logger.error(f"查询供应商列表失败: {e}")
        return f"错误: {str(e)}"


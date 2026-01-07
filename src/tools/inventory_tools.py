"""库存查询工具集

提供库存查询相关的工具函数供Agent调用
"""

from langchain.tools import tool
from typing import Optional, Dict, Any
from loguru import logger

# 全局数据客户端实例（将在Agent初始化时设置）
# 可以是 LaravelAPIClient 或 DatabaseClient
_data_client = None


def set_data_client(client):
    """设置全局数据客户端实例
    
    Args:
        client: LaravelAPIClient 或 DatabaseClient 实例
    """
    global _data_client
    _data_client = client


@tool
def get_warehouse_inventory(warehouse_id: int, product_id: Optional[int] = None) -> str:
    """查询指定仓库的库存信息
    
    Args:
        warehouse_id: 仓库ID
        product_id: 产品ID（可选，不填则返回所有产品的库存）
    
    Returns:
        库存信息的JSON字符串
    """
    try:
        logger.info(f"查询仓库库存: warehouse_id={warehouse_id}, product_id={product_id}")
        result = _data_client.get_warehouse_inventory(warehouse_id, product_id)
        return str(result)
    except Exception as e:
        logger.error(f"查询仓库库存失败: {e}")
        return f"错误: {str(e)}"


@tool
def get_product_inventory_across_warehouses(product_id: int) -> str:
    """查询某产品在所有仓库的库存分布
    
    这个工具用于了解某个产品在各个仓库的库存情况，可以帮助识别库存不均衡的情况。
    
    Args:
        product_id: 产品ID
        
    Returns:
        各仓库的库存信息列表（JSON字符串）
    """
    try:
        logger.info(f"查询产品跨仓库库存: product_id={product_id}")
        result = _data_client.get_product_inventory(product_id)
        return str(result)
    except Exception as e:
        logger.error(f"查询产品跨仓库库存失败: {e}")
        return f"错误: {str(e)}"


@tool
def get_low_stock_products(warehouse_id: Optional[int] = None) -> str:
    """查询库存不足的产品（低于alert_quantity预警值）
    
    这个工具用于识别需要补货的产品。
    
    Args:
        warehouse_id: 仓库ID（可选，不填则查询所有仓库）
        
    Returns:
        库存不足的产品列表（JSON字符串）
    """
    try:
        logger.info(f"查询低库存产品: warehouse_id={warehouse_id}")
        result = _data_client.get_low_stock_products(warehouse_id)
        return str(result)
    except Exception as e:
        logger.error(f"查询低库存产品失败: {e}")
        return f"错误: {str(e)}"


@tool
def get_product_details(product_id: int) -> str:
    """获取产品详细信息
    
    包括产品名称、代码、是否有变体、是否批次管理、预警库存量等信息。
    
    Args:
        product_id: 产品ID
        
    Returns:
        产品详细信息（JSON字符串）
    """
    try:
        logger.info(f"查询产品详情: product_id={product_id}")
        result = _data_client.get_product_details(product_id)
        return str(result)
    except Exception as e:
        logger.error(f"查询产品详情失败: {e}")
        return f"错误: {str(e)}"


@tool
def get_warehouses() -> str:
    """获取所有活跃仓库列表
    
    Returns:
        仓库列表（JSON字符串）
    """
    try:
        logger.info("查询仓库列表")
        result = _data_client.get_warehouses(is_active=True)
        return str(result)
    except Exception as e:
        logger.error(f"查询仓库列表失败: {e}")
        return f"错误: {str(e)}"


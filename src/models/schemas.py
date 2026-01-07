"""数据模型定义

基于POSPro数据库结构定义的Pydantic模型
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import IntEnum


class TransferStatus(IntEnum):
    """调货状态枚举"""
    COMPLETED = 1
    PENDING = 2
    SENT = 3


class Warehouse(BaseModel):
    """仓库模型"""
    id: int
    name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    is_active: bool = True


class ProductInventory(BaseModel):
    """产品库存模型"""
    product_id: int
    product_name: str
    product_code: str
    warehouse_id: int
    warehouse_name: str
    variant_id: Optional[int] = None
    variant_name: Optional[str] = None
    product_batch_id: Optional[int] = None
    imei_number: Optional[str] = None
    qty: float
    alert_quantity: Optional[float] = None
    price: Optional[float] = None
    is_variant: bool = False
    is_batch: bool = False
    is_imei: bool = False


class TransferRecord(BaseModel):
    """调货记录模型"""
    id: int
    reference_no: str
    status: TransferStatus
    from_warehouse_id: int
    from_warehouse_name: str
    to_warehouse_id: int
    to_warehouse_name: str
    total_qty: float
    total_cost: float
    shipping_cost: Optional[float] = None
    note: Optional[str] = None
    created_at: datetime


class TransferItem(BaseModel):
    """调货明细模型"""
    id: int
    transfer_id: int
    product_id: int
    product_name: str
    variant_id: Optional[int] = None
    variant_name: Optional[str] = None
    shipped_qty: float
    received_qty: Optional[float] = None
    net_unit_cost: float


class TransferSuggestion(BaseModel):
    """调货建议模型"""
    product_id: int
    product_name: str
    product_code: str
    variant_id: Optional[int] = None
    variant_name: Optional[str] = None
    from_warehouse_id: int
    from_warehouse_name: str
    from_warehouse_current_qty: float
    from_warehouse_days_of_stock: float
    to_warehouse_id: int
    to_warehouse_name: str
    to_warehouse_current_qty: float
    to_warehouse_days_of_stock: float
    suggested_qty: float
    estimated_cost: float
    estimated_shipping: float
    priority: str = Field(..., description="优先级: high/medium/low")
    reason: str = Field(..., description="调货理由")
    expected_benefit: str = Field(..., description="预期效果")


class PurchaseRecord(BaseModel):
    """采购记录模型"""
    id: int
    reference_no: str
    supplier_id: int
    supplier_name: str
    warehouse_id: int
    warehouse_name: str
    total_qty: float
    total_cost: float
    status: int
    payment_status: int
    created_at: datetime


class RestockSuggestion(BaseModel):
    """补货建议模型"""
    product_id: int
    product_name: str
    product_code: str
    warehouse_id: int
    warehouse_name: str
    current_qty: float
    alert_quantity: float
    avg_daily_sales: float
    days_until_stockout: int = Field(..., description="预计缺货天数")
    suggested_restock_qty: float
    supplier_id: Optional[int] = None
    supplier_name: Optional[str] = None
    estimated_cost: float
    urgency: str = Field(..., description="紧急程度: critical/high/medium/low")
    reason: str = Field(..., description="补货理由")


class SalesData(BaseModel):
    """销售数据模型"""
    product_id: int
    warehouse_id: int
    date: datetime
    qty_sold: float
    total_amount: float


class SalesAnalytics(BaseModel):
    """销售分析模型"""
    product_id: int
    product_name: str
    warehouse_id: int
    warehouse_name: str
    period_days: int
    total_sales_qty: float
    total_sales_amount: float
    avg_daily_sales: float
    trend: str = Field(..., description="趋势: increasing/stable/decreasing")
    growth_rate: Optional[float] = None


class SupplierInfo(BaseModel):
    """供应商信息模型"""
    id: int
    name: str
    company: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    lead_time_days: Optional[int] = Field(None, description="供货周期（天）")


class InventoryHealthReport(BaseModel):
    """库存健康报告模型"""
    warehouse_id: Optional[int] = None
    warehouse_name: Optional[str] = None
    total_products: int
    out_of_stock_count: int = Field(..., description="缺货产品数量")
    low_stock_count: int = Field(..., description="库存不足产品数量")
    overstock_count: int = Field(..., description="库存过剩产品数量")
    healthy_stock_count: int = Field(..., description="库存健康产品数量")
    avg_days_of_stock: Optional[float] = Field(None, description="平均库存天数")
    stockout_rate: float = Field(..., description="缺货率")
    health_score: float = Field(..., ge=0, le=100, description="健康评分(0-100)")


class WarehousePerformance(BaseModel):
    """仓库表现模型"""
    warehouse_id: int
    warehouse_name: str
    total_sales_amount: float
    stockout_rate: float = Field(..., description="缺货率")
    inventory_turnover_rate: Optional[float] = Field(None, description="库存周转率")
    transfer_count: int = Field(..., description="调货次数")
    avg_days_to_restock: Optional[float] = Field(None, description="平均补货天数")


class DemandForecast(BaseModel):
    """需求预测模型"""
    product_id: int
    product_name: str
    warehouse_id: int
    warehouse_name: str
    forecast_days: int
    predicted_total_demand: float
    predicted_daily_demand: float
    confidence_level: str = Field(..., description="置信度: high/medium/low")
    trend: str
    seasonal_factor: Optional[float] = None


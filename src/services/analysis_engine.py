"""分析引擎

实现调货和补货的核心分析算法
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from loguru import logger

from ..models.schemas import (
    ProductInventory,
    TransferSuggestion,
    RestockSuggestion,
    SalesAnalytics,
    DemandForecast
)


class AnalysisEngine:
    """库存分析引擎
    
    实现调货优化和补货建议的核心算法
    """
    
    def __init__(
        self,
        critical_days: int = 3,
        high_priority_days: int = 7,
        medium_priority_days: int = 14,
        surplus_days: int = 30
    ):
        """初始化分析引擎
        
        Args:
            critical_days: 紧急阈值（天）
            high_priority_days: 高优先级阈值（天）
            medium_priority_days: 中等优先级阈值（天）
            surplus_days: 库存过剩阈值（天）
        """
        self.critical_days = critical_days
        self.high_priority_days = high_priority_days
        self.medium_priority_days = medium_priority_days
        self.surplus_days = surplus_days
    
    def calculate_days_of_stock(self, current_qty: float, avg_daily_sales: float) -> float:
        """计算库存天数
        
        Args:
            current_qty: 当前库存数量
            avg_daily_sales: 平均日销量
            
        Returns:
            库存天数（如果没有销售则返回999表示无限大）
        """
        if avg_daily_sales <= 0:
            return 999.0
        return current_qty / avg_daily_sales
    
    def analyze_transfer_opportunities(
        self,
        inventories: List[Dict[str, Any]],
        sales_data: Dict[int, Dict[int, float]]  # {product_id: {warehouse_id: avg_daily_sales}}
    ) -> List[TransferSuggestion]:
        """分析调货机会
        
        算法逻辑：
        1. 计算各仓库的库存天数
        2. 识别surplus仓库（库存天数 > surplus_days）
        3. 识别shortage仓库（库存天数 < high_priority_days）
        4. 生成调货建议
        
        Args:
            inventories: 库存数据列表
            sales_data: 销售数据字典
            
        Returns:
            调货建议列表
        """
        suggestions = []
        
        # 按产品分组
        product_groups: Dict[int, List[Dict]] = {}
        for inv in inventories:
            product_id = inv['product_id']
            if product_id not in product_groups:
                product_groups[product_id] = []
            product_groups[product_id].append(inv)
        
        # 分析每个产品
        for product_id, product_invs in product_groups.items():
            # 获取销售数据
            product_sales = sales_data.get(product_id, {})
            
            # 计算各仓库库存天数
            enriched_invs = []
            for inv in product_invs:
                warehouse_id = inv['warehouse_id']
                avg_sales = product_sales.get(warehouse_id, 0)
                days_of_stock = self.calculate_days_of_stock(inv['qty'], avg_sales)
                
                enriched_invs.append({
                    **inv,
                    'avg_daily_sales': avg_sales,
                    'days_of_stock': days_of_stock
                })
            
            # 识别surplus和shortage仓库
            surplus_invs = [inv for inv in enriched_invs if inv['days_of_stock'] > self.surplus_days]
            shortage_invs = [inv for inv in enriched_invs if inv['days_of_stock'] < self.high_priority_days]
            
            # 生成调货建议
            for shortage_inv in shortage_invs:
                for surplus_inv in surplus_invs:
                    if surplus_inv['warehouse_id'] == shortage_inv['warehouse_id']:
                        continue
                    
                    # 计算调货数量
                    needed_qty = self._calculate_needed_qty(shortage_inv)
                    available_qty = self._calculate_available_qty(surplus_inv)
                    transfer_qty = min(needed_qty, available_qty)
                    
                    if transfer_qty > 0:
                        # 确定优先级
                        if shortage_inv['days_of_stock'] < self.critical_days:
                            priority = 'high'
                            urgency_desc = f"仅剩{shortage_inv['days_of_stock']:.1f}天库存"
                        elif shortage_inv['days_of_stock'] < self.high_priority_days:
                            priority = 'medium'
                            urgency_desc = f"剩余{shortage_inv['days_of_stock']:.1f}天库存"
                        else:
                            priority = 'low'
                            urgency_desc = f"剩余{shortage_inv['days_of_stock']:.1f}天库存"
                        
                        # 估算成本（简化版）
                        unit_cost = surplus_inv.get('price', 0) or 0
                        estimated_cost = transfer_qty * unit_cost
                        estimated_shipping = estimated_cost * 0.1  # 假设运输成本为产品成本的10%
                        
                        suggestion = TransferSuggestion(
                            product_id=product_id,
                            product_name=shortage_inv.get('product_name', ''),
                            product_code=shortage_inv.get('product_code', ''),
                            variant_id=shortage_inv.get('variant_id'),
                            variant_name=shortage_inv.get('variant_name'),
                            from_warehouse_id=surplus_inv['warehouse_id'],
                            from_warehouse_name=surplus_inv.get('warehouse_name', ''),
                            from_warehouse_current_qty=surplus_inv['qty'],
                            from_warehouse_days_of_stock=surplus_inv['days_of_stock'],
                            to_warehouse_id=shortage_inv['warehouse_id'],
                            to_warehouse_name=shortage_inv.get('warehouse_name', ''),
                            to_warehouse_current_qty=shortage_inv['qty'],
                            to_warehouse_days_of_stock=shortage_inv['days_of_stock'],
                            suggested_qty=transfer_qty,
                            estimated_cost=estimated_cost,
                            estimated_shipping=estimated_shipping,
                            priority=priority,
                            reason=f"目标仓库{urgency_desc}，源仓库库存充足（{surplus_inv['days_of_stock']:.1f}天）",
                            expected_benefit=f"预计可避免缺货，保障{shortage_inv['avg_daily_sales']:.1f}件/天的销售需求"
                        )
                        suggestions.append(suggestion)
        
        # 按优先级排序
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        suggestions.sort(key=lambda x: priority_order.get(x.priority, 3))
        
        return suggestions
    
    def _calculate_needed_qty(self, inv: Dict[str, Any]) -> float:
        """计算需要的数量（补充到14天库存）"""
        target_days = self.medium_priority_days
        avg_sales = inv.get('avg_daily_sales', 0)
        current_qty = inv.get('qty', 0)
        needed = (target_days * avg_sales) - current_qty
        return max(0, needed)
    
    def _calculate_available_qty(self, inv: Dict[str, Any]) -> float:
        """计算可调出的数量（保留14天库存）"""
        safety_days = self.medium_priority_days
        avg_sales = inv.get('avg_daily_sales', 0)
        current_qty = inv.get('qty', 0)
        safety_stock = safety_days * avg_sales
        available = current_qty - safety_stock
        return max(0, available)
    
    def analyze_restock_needs(
        self,
        inventories: List[Dict[str, Any]],
        sales_data: Dict[int, Dict[int, float]],
        suppliers: Optional[Dict[int, Dict[str, Any]]] = None
    ) -> List[RestockSuggestion]:
        """分析补货需求
        
        Args:
            inventories: 库存数据列表
            sales_data: 销售数据字典
            suppliers: 供应商信息字典 {product_id: supplier_info}
            
        Returns:
            补货建议列表
        """
        suggestions = []
        suppliers = suppliers or {}
        
        for inv in inventories:
            product_id = inv['product_id']
            warehouse_id = inv['warehouse_id']
            current_qty = inv['qty']
            alert_qty = inv.get('alert_quantity', 0) or 0
            
            # 获取销售数据
            avg_sales = sales_data.get(product_id, {}).get(warehouse_id, 0)
            
            if avg_sales <= 0:
                # 没有销售数据，跳过
                continue
            
            # 计算库存天数
            days_of_stock = self.calculate_days_of_stock(current_qty, avg_sales)
            
            # 判断是否需要补货
            if current_qty <= alert_qty or days_of_stock < self.medium_priority_days:
                # 确定紧急程度
                if days_of_stock < self.critical_days:
                    urgency = 'critical'
                    urgency_desc = f"紧急！预计{days_of_stock:.1f}天内缺货"
                elif days_of_stock < self.high_priority_days:
                    urgency = 'high'
                    urgency_desc = f"预计{days_of_stock:.1f}天内缺货"
                elif days_of_stock < self.medium_priority_days:
                    urgency = 'medium'
                    urgency_desc = f"预计{days_of_stock:.1f}天内缺货"
                else:
                    urgency = 'low'
                    urgency_desc = "库存低于预警值"
                
                # 计算建议补货量（补充到30天库存）
                target_days = 30
                suggested_qty = max(
                    (target_days * avg_sales) - current_qty,
                    alert_qty - current_qty
                )
                
                # 获取供应商信息
                supplier_info = suppliers.get(product_id, {})
                supplier_id = supplier_info.get('id')
                supplier_name = supplier_info.get('name')
                
                # 估算成本
                unit_cost = inv.get('price', 0) or 0
                estimated_cost = suggested_qty * unit_cost
                
                suggestion = RestockSuggestion(
                    product_id=product_id,
                    product_name=inv.get('product_name', ''),
                    product_code=inv.get('product_code', ''),
                    warehouse_id=warehouse_id,
                    warehouse_name=inv.get('warehouse_name', ''),
                    current_qty=current_qty,
                    alert_quantity=alert_qty,
                    avg_daily_sales=avg_sales,
                    days_until_stockout=int(days_of_stock),
                    suggested_restock_qty=suggested_qty,
                    supplier_id=supplier_id,
                    supplier_name=supplier_name,
                    estimated_cost=estimated_cost,
                    urgency=urgency,
                    reason=urgency_desc
                )
                suggestions.append(suggestion)
        
        # 按紧急程度排序
        urgency_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
        suggestions.sort(key=lambda x: urgency_order.get(x.urgency, 4))
        
        return suggestions
    
    def predict_demand(
        self,
        sales_history: List[float],
        forecast_days: int = 14
    ) -> DemandForecast:
        """预测未来需求
        
        使用移动平均和趋势分析进行简单预测
        
        Args:
            sales_history: 历史销售数据（按日期排序）
            forecast_days: 预测天数
            
        Returns:
            需求预测结果
        """
        if not sales_history or len(sales_history) < 7:
            raise ValueError("销售历史数据不足，至少需要7天数据")
        
        # 计算不同周期的平均值
        avg_7d = sum(sales_history[-7:]) / 7 if len(sales_history) >= 7 else 0
        avg_14d = sum(sales_history[-14:]) / 14 if len(sales_history) >= 14 else avg_7d
        avg_30d = sum(sales_history[-30:]) / 30 if len(sales_history) >= 30 else avg_14d
        
        # 判断趋势
        if avg_7d > avg_14d * 1.1:
            trend = "increasing"
            base_daily_sales = avg_7d
            confidence = "medium"
        elif avg_7d < avg_14d * 0.9:
            trend = "decreasing"
            base_daily_sales = avg_7d
            confidence = "medium"
        else:
            trend = "stable"
            base_daily_sales = avg_14d
            confidence = "high"
        
        # 预测总需求
        predicted_total = base_daily_sales * forecast_days
        
        # 注意：这是一个简化的预测模型，实际应用中可能需要更复杂的时间序列模型
        logger.debug(f"需求预测: 趋势={trend}, 日均={base_daily_sales:.2f}, 预测{forecast_days}天={predicted_total:.2f}")
        
        # 返回预测结果（需要在外部创建完整的DemandForecast对象）
        return {
            'forecast_days': forecast_days,
            'predicted_total_demand': predicted_total,
            'predicted_daily_demand': base_daily_sales,
            'confidence_level': confidence,
            'trend': trend,
            'seasonal_factor': None
        }


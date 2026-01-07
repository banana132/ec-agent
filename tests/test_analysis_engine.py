"""分析引擎测试"""

import pytest
from src.services.analysis_engine import AnalysisEngine


class TestAnalysisEngine:
    """测试分析引擎"""
    
    def setup_method(self):
        """测试前设置"""
        self.engine = AnalysisEngine(
            critical_days=3,
            high_priority_days=7,
            medium_priority_days=14,
            surplus_days=30
        )
    
    def test_calculate_days_of_stock(self):
        """测试库存天数计算"""
        # 正常情况
        days = self.engine.calculate_days_of_stock(100, 10)
        assert days == 10.0
        
        # 无销售
        days = self.engine.calculate_days_of_stock(100, 0)
        assert days == 999.0
        
        # 低库存高销量
        days = self.engine.calculate_days_of_stock(5, 10)
        assert days == 0.5
    
    def test_analyze_transfer_opportunities(self):
        """测试调货机会分析"""
        inventories = [
            {
                'product_id': 1,
                'product_name': 'Test Product',
                'product_code': 'TP001',
                'warehouse_id': 1,
                'warehouse_name': 'Warehouse A',
                'qty': 200,  # 大量库存
                'price': 100
            },
            {
                'product_id': 1,
                'product_name': 'Test Product',
                'product_code': 'TP001',
                'warehouse_id': 2,
                'warehouse_name': 'Warehouse B',
                'qty': 10,  # 低库存
                'price': 100
            }
        ]
        
        sales_data = {
            1: {  # product_id
                1: 5,   # warehouse 1: 5件/天
                2: 5    # warehouse 2: 5件/天
            }
        }
        
        suggestions = self.engine.analyze_transfer_opportunities(inventories, sales_data)
        
        # 应该生成从warehouse 1到warehouse 2的调货建议
        assert len(suggestions) > 0
        assert suggestions[0].from_warehouse_id == 1
        assert suggestions[0].to_warehouse_id == 2
        assert suggestions[0].priority in ['high', 'medium', 'low']
    
    def test_analyze_restock_needs(self):
        """测试补货需求分析"""
        inventories = [
            {
                'product_id': 1,
                'product_name': 'Test Product',
                'product_code': 'TP001',
                'warehouse_id': 1,
                'warehouse_name': 'Warehouse A',
                'qty': 5,  # 低库存
                'alert_quantity': 20,
                'price': 100
            }
        ]
        
        sales_data = {
            1: {  # product_id
                1: 10  # 日均销售10件
            }
        }
        
        suggestions = self.engine.analyze_restock_needs(inventories, sales_data)
        
        # 应该生成补货建议
        assert len(suggestions) > 0
        assert suggestions[0].urgency == 'critical'  # 因为不到1天就缺货
        assert suggestions[0].suggested_restock_qty > 0
    
    def test_predict_demand(self):
        """测试需求预测"""
        # 上升趋势
        sales_history = [5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11]
        forecast = self.engine.predict_demand(sales_history, forecast_days=7)
        
        assert forecast['trend'] == 'increasing'
        assert forecast['predicted_total_demand'] > 0
        
        # 稳定趋势
        sales_history = [10] * 30
        forecast = self.engine.predict_demand(sales_history, forecast_days=7)
        
        assert forecast['trend'] == 'stable'
        assert forecast['predicted_daily_demand'] == 10.0


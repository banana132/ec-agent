"""API客户端测试"""

import pytest
from unittest.mock import Mock, patch
from src.services.laravel_api_client import LaravelAPIClient


class TestLaravelAPIClient:
    """测试Laravel API客户端"""
    
    def setup_method(self):
        """测试前设置"""
        self.api_client = LaravelAPIClient(
            base_url="http://localhost:8000",
            api_token="test_token"
        )
    
    def test_init(self):
        """测试初始化"""
        assert self.api_client.base_url == "http://localhost:8000"
        assert "Bearer test_token" in self.api_client.headers["Authorization"]
    
    @patch('requests.Session.request')
    def test_get_warehouse_inventory(self, mock_request):
        """测试获取仓库库存"""
        # Mock响应
        mock_response = Mock()
        mock_response.json.return_value = {
            'success': True,
            'inventories': []
        }
        mock_response.raise_for_status = Mock()
        mock_request.return_value = mock_response
        
        # 调用
        result = self.api_client.get_warehouse_inventory(1)
        
        # 验证
        assert result['success'] is True
        mock_request.assert_called_once()
    
    @patch('requests.Session.request')
    def test_get_product_inventory(self, mock_request):
        """测试获取产品库存"""
        mock_response = Mock()
        mock_response.json.return_value = {
            'success': True,
            'product': {'id': 1, 'name': 'Test Product'},
            'inventories': []
        }
        mock_response.raise_for_status = Mock()
        mock_request.return_value = mock_response
        
        result = self.api_client.get_product_inventory(1)
        
        assert result['success'] is True
        assert result['product']['id'] == 1
    
    @patch('requests.Session.request')
    def test_get_sales_trend(self, mock_request):
        """测试获取销售趋势"""
        mock_response = Mock()
        mock_response.json.return_value = {
            'success': True,
            'product_id': 1,
            'total_sales_qty': 100,
            'avg_daily_sales': 3.33,
            'trend': 'increasing'
        }
        mock_response.raise_for_status = Mock()
        mock_request.return_value = mock_response
        
        result = self.api_client.get_sales_trend(1, days=30)
        
        assert result['success'] is True
        assert result['trend'] == 'increasing'


"""Pytest配置文件"""

import pytest
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


@pytest.fixture
def mock_config():
    """模拟配置"""
    from unittest.mock import Mock
    config = Mock()
    config.POSPRO_API_URL = "http://localhost:8000"
    config.POSPRO_API_TOKEN = "test_token"
    config.LLM_MODEL = "gpt-4"
    config.LLM_TEMPERATURE = 0
    config.MAX_ITERATIONS = 10
    config.ENABLE_VERBOSE = False
    return config


@pytest.fixture
def mock_api_client():
    """模拟API客户端"""
    from unittest.mock import Mock
    client = Mock()
    
    # Mock方法
    client.get_warehouse_inventory.return_value = {
        'success': True,
        'inventories': []
    }
    client.get_product_inventory.return_value = {
        'success': True,
        'product': {'id': 1, 'name': 'Test'},
        'inventories': []
    }
    client.get_sales_trend.return_value = {
        'success': True,
        'avg_daily_sales': 5.0,
        'trend': 'stable'
    }
    
    return client


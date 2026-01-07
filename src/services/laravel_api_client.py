"""Laravel API客户端

与POSPro Laravel后端通信的HTTP客户端封装
"""

import requests
from typing import Optional, Dict, Any, List
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential


class LaravelAPIClient:
    """Laravel API客户端
    
    封装与POSPro系统的HTTP通信，支持重试和错误处理
    """
    
    def __init__(self, base_url: str, api_token: str, timeout: int = 30):
        """初始化客户端
        
        Args:
            base_url: API基础URL，如 http://localhost:8000
            api_token: Laravel Sanctum认证令牌
            timeout: 请求超时时间（秒）
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        logger.info(f"LaravelAPIClient初始化完成，API地址: {self.base_url}")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """发送HTTP请求（带重试机制）
        
        Args:
            method: HTTP方法 (GET/POST/PUT/DELETE)
            endpoint: API端点（不含base_url）
            params: URL查询参数
            json_data: JSON请求体
            **kwargs: 其他requests参数
            
        Returns:
            响应数据字典
            
        Raises:
            requests.exceptions.RequestException: 请求失败
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        try:
            logger.debug(f"API请求: {method} {url}, params={params}, data={json_data}")
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                json=json_data,
                timeout=self.timeout,
                **kwargs
            )
            response.raise_for_status()
            result = response.json()
            logger.debug(f"API响应: {result}")
            return result
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API请求失败: {method} {url}, 错误: {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"响应状态码: {e.response.status_code}, 响应内容: {e.response.text}")
            raise
    
    # ==================== 库存查询 API ====================
    
    def get_warehouse_inventory(
        self,
        warehouse_id: int,
        product_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """获取仓库库存
        
        Args:
            warehouse_id: 仓库ID
            product_id: 产品ID（可选）
            
        Returns:
            库存数据
        """
        params = {}
        if product_id:
            params['product_id'] = product_id
        
        return self._request(
            "GET",
            f"/api/agent/inventory/warehouse/{warehouse_id}",
            params=params
        )
    
    def get_product_inventory(self, product_id: int) -> Dict[str, Any]:
        """获取产品在所有仓库的库存分布
        
        Args:
            product_id: 产品ID
            
        Returns:
            各仓库库存数据列表
        """
        return self._request("GET", f"/api/agent/inventory/product/{product_id}")
    
    def get_low_stock_products(
        self,
        warehouse_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """获取低库存产品列表
        
        Args:
            warehouse_id: 仓库ID（可选，不填则查询所有仓库）
            
        Returns:
            低库存产品列表
        """
        params = {}
        if warehouse_id:
            params['warehouse_id'] = warehouse_id
        
        return self._request("GET", "/api/agent/inventory/low-stock", params=params)
    
    # ==================== 产品信息 API ====================
    
    def get_product_details(self, product_id: int) -> Dict[str, Any]:
        """获取产品详细信息
        
        Args:
            product_id: 产品ID
            
        Returns:
            产品详细信息
        """
        return self._request("GET", f"/api/agent/products/{product_id}")
    
    def get_product_suppliers(self, product_id: int) -> Dict[str, Any]:
        """获取产品的供应商信息
        
        Args:
            product_id: 产品ID
            
        Returns:
            供应商列表
        """
        return self._request("GET", f"/api/agent/products/{product_id}/suppliers")
    
    # ==================== 调货相关 API ====================
    
    def get_transfer_history(
        self,
        from_warehouse_id: Optional[int] = None,
        to_warehouse_id: Optional[int] = None,
        days: int = 30,
        product_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """获取历史调货记录
        
        Args:
            from_warehouse_id: 源仓库ID（可选）
            to_warehouse_id: 目标仓库ID（可选）
            days: 查询天数
            product_id: 产品ID（可选）
            
        Returns:
            调货记录列表
        """
        params = {'days': days}
        if from_warehouse_id:
            params['from_warehouse_id'] = from_warehouse_id
        if to_warehouse_id:
            params['to_warehouse_id'] = to_warehouse_id
        if product_id:
            params['product_id'] = product_id
        
        return self._request("GET", "/api/agent/transfers/history", params=params)
    
    def estimate_transfer_cost(
        self,
        from_warehouse_id: int,
        to_warehouse_id: int,
        product_id: int,
        qty: float
    ) -> Dict[str, Any]:
        """估算调货成本
        
        Args:
            from_warehouse_id: 源仓库ID
            to_warehouse_id: 目标仓库ID
            product_id: 产品ID
            qty: 调货数量
            
        Returns:
            成本估算数据
        """
        return self._request(
            "POST",
            "/api/agent/transfers/estimate-cost",
            json_data={
                'from_warehouse_id': from_warehouse_id,
                'to_warehouse_id': to_warehouse_id,
                'product_id': product_id,
                'qty': qty
            }
        )
    
    # ==================== 采购相关 API ====================
    
    def get_purchase_history(
        self,
        product_id: Optional[int] = None,
        supplier_id: Optional[int] = None,
        warehouse_id: Optional[int] = None,
        days: int = 90
    ) -> Dict[str, Any]:
        """获取历史采购记录
        
        Args:
            product_id: 产品ID（可选）
            supplier_id: 供应商ID（可选）
            warehouse_id: 仓库ID（可选）
            days: 查询天数
            
        Returns:
            采购记录列表
        """
        params = {'days': days}
        if product_id:
            params['product_id'] = product_id
        if supplier_id:
            params['supplier_id'] = supplier_id
        if warehouse_id:
            params['warehouse_id'] = warehouse_id
        
        return self._request("GET", "/api/agent/purchases/history", params=params)
    
    # ==================== 数据分析 API ====================
    
    def get_sales_trend(
        self,
        product_id: int,
        warehouse_id: Optional[int] = None,
        days: int = 30
    ) -> Dict[str, Any]:
        """获取销售趋势分析
        
        Args:
            product_id: 产品ID
            warehouse_id: 仓库ID（可选）
            days: 分析天数
            
        Returns:
            销售趋势数据
        """
        params = {
            'product_id': product_id,
            'days': days
        }
        if warehouse_id:
            params['warehouse_id'] = warehouse_id
        
        return self._request("GET", "/api/agent/analytics/sales-trend", params=params)
    
    def get_sales_data(
        self,
        product_id: int,
        warehouse_id: Optional[int] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        days: int = 30
    ) -> Dict[str, Any]:
        """获取销售数据明细
        
        Args:
            product_id: 产品ID
            warehouse_id: 仓库ID（可选）
            start_date: 开始日期（YYYY-MM-DD）
            end_date: 结束日期（YYYY-MM-DD）
            days: 如果未指定日期范围，则查询最近N天
            
        Returns:
            销售数据列表
        """
        params = {'product_id': product_id, 'days': days}
        if warehouse_id:
            params['warehouse_id'] = warehouse_id
        if start_date:
            params['start_date'] = start_date
        if end_date:
            params['end_date'] = end_date
        
        return self._request("GET", "/api/agent/analytics/sales-data", params=params)
    
    def get_inventory_health(
        self,
        warehouse_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """获取库存健康度报告
        
        Args:
            warehouse_id: 仓库ID（可选，不填则查询所有仓库）
            
        Returns:
            库存健康度报告
        """
        params = {}
        if warehouse_id:
            params['warehouse_id'] = warehouse_id
        
        return self._request("GET", "/api/agent/analytics/inventory-health", params=params)
    
    def get_warehouse_comparison(self) -> Dict[str, Any]:
        """获取仓库对比分析
        
        Returns:
            各仓库表现对比数据
        """
        return self._request("GET", "/api/agent/analytics/warehouse-comparison")
    
    # ==================== 通用查询 API ====================
    
    def get_warehouses(self, active_only: bool = True) -> Dict[str, Any]:
        """获取仓库列表
        
        Args:
            active_only: 是否只返回活跃仓库
            
        Returns:
            仓库列表
        """
        params = {'active_only': active_only}
        return self._request("GET", "/api/agent/warehouses", params=params)
    
    def get_suppliers(self) -> Dict[str, Any]:
        """获取供应商列表
        
        Returns:
            供应商列表
        """
        return self._request("GET", "/api/agent/suppliers")


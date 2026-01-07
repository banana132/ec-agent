"""数据库直连客户端

直接从MySQL数据库读取POSPro数据，作为API方式的替代方案
"""

import mysql.connector
from mysql.connector import Error
from typing import Optional, Dict, Any, List
from loguru import logger
from contextlib import contextmanager


class DatabaseClient:
    """数据库直连客户端
    
    直接连接MySQL数据库读取库存数据，性能更高
    """
    
    def __init__(
        self,
        host: str,
        port: int,
        database: str,
        user: str,
        password: str,
        charset: str = "utf8mb4"
    ):
        """初始化数据库客户端
        
        Args:
            host: 数据库主机地址
            port: 数据库端口
            database: 数据库名称
            user: 数据库用户名
            password: 数据库密码
            charset: 字符集，默认utf8mb4
        """
        self.config = {
            'host': host,
            'port': port,
            'database': database,
            'user': user,
            'password': password,
            'charset': charset,
            'autocommit': True,
            'raise_on_warnings': False
        }
        
        # 测试连接
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                cursor.fetchone()
            logger.info(f"DatabaseClient初始化完成，数据库: {database}@{host}:{port}")
        except Error as e:
            logger.error(f"数据库连接失败: {e}")
            raise
    
    @contextmanager
    def _get_connection(self):
        """获取数据库连接（上下文管理器）
        
        自动管理连接的打开和关闭
        """
        conn = None
        try:
            conn = mysql.connector.connect(**self.config)
            yield conn
        except Error as e:
            logger.error(f"数据库操作错误: {e}")
            raise
        finally:
            if conn and conn.is_connected():
                conn.close()
    
    def _execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """执行查询并返回结果
        
        Args:
            query: SQL查询语句
            params: 查询参数
            
        Returns:
            查询结果列表（字典格式）
        """
        with self._get_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params or ())
            results = cursor.fetchall()
            cursor.close()
            return results
    
    def get_warehouse_inventory(
        self,
        warehouse_id: int,
        product_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """查询指定仓库的库存信息
        
        Args:
            warehouse_id: 仓库ID
            product_id: 产品ID（可选）
            
        Returns:
            库存信息列表
        """
        query = """
            SELECT 
                pw.id,
                pw.product_id,
                p.name as product_name,
                p.code as product_code,
                pw.warehouse_id,
                w.name as warehouse_name,
                pw.product_variant_id as variant_id,
                pv.name as variant_name,
                pw.qty,
                p.alert_quantity,
                pw.price,
                p.is_variant,
                p.is_batch,
                p.is_imei
            FROM product_warehouse pw
            INNER JOIN products p ON pw.product_id = p.id
            INNER JOIN warehouses w ON pw.warehouse_id = w.id
            LEFT JOIN product_variants pv ON pw.product_variant_id = pv.id
            WHERE pw.warehouse_id = %s
                AND p.deleted_at IS NULL
                AND w.deleted_at IS NULL
        """
        
        params = [warehouse_id]
        
        if product_id:
            query += " AND pw.product_id = %s"
            params.append(product_id)
        
        query += " ORDER BY p.name"
        
        try:
            logger.debug(f"查询仓库库存: warehouse_id={warehouse_id}, product_id={product_id}")
            results = self._execute_query(query, tuple(params))
            logger.info(f"查询到 {len(results)} 条库存记录")
            return results
        except Exception as e:
            logger.error(f"查询仓库库存失败: {e}")
            raise
    
    def get_product_inventory(self, product_id: int) -> List[Dict[str, Any]]:
        """查询某产品在所有仓库的库存分布
        
        Args:
            product_id: 产品ID
            
        Returns:
            各仓库的库存信息列表
        """
        query = """
            SELECT 
                pw.id,
                pw.product_id,
                p.name as product_name,
                p.code as product_code,
                pw.warehouse_id,
                w.name as warehouse_name,
                pw.product_variant_id as variant_id,
                pv.name as variant_name,
                pw.qty,
                p.alert_quantity,
                pw.price,
                p.is_variant,
                p.is_batch,
                p.is_imei
            FROM product_warehouse pw
            INNER JOIN products p ON pw.product_id = p.id
            INNER JOIN warehouses w ON pw.warehouse_id = w.id
            LEFT JOIN product_variants pv ON pw.product_variant_id = pv.id
            WHERE pw.product_id = %s
                AND p.deleted_at IS NULL
                AND w.deleted_at IS NULL
            ORDER BY w.name
        """
        
        try:
            logger.debug(f"查询产品跨仓库库存: product_id={product_id}")
            results = self._execute_query(query, (product_id,))
            logger.info(f"查询到 {len(results)} 个仓库的库存")
            return results
        except Exception as e:
            logger.error(f"查询产品跨仓库库存失败: {e}")
            raise
    
    def get_low_stock_products(
        self,
        warehouse_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """查询库存不足的产品
        
        Args:
            warehouse_id: 仓库ID（可选）
            
        Returns:
            库存不足的产品列表
        """
        query = """
            SELECT 
                pw.id,
                pw.product_id,
                p.name as product_name,
                p.code as product_code,
                pw.warehouse_id,
                w.name as warehouse_name,
                pw.product_variant_id as variant_id,
                pv.name as variant_name,
                pw.qty,
                p.alert_quantity,
                pw.price,
                (p.alert_quantity - pw.qty) as shortage
            FROM product_warehouse pw
            INNER JOIN products p ON pw.product_id = p.id
            INNER JOIN warehouses w ON pw.warehouse_id = w.id
            LEFT JOIN product_variants pv ON pw.product_variant_id = pv.id
            WHERE pw.qty < p.alert_quantity
                AND p.deleted_at IS NULL
                AND w.deleted_at IS NULL
        """
        
        params = []
        
        if warehouse_id:
            query += " AND pw.warehouse_id = %s"
            params.append(warehouse_id)
        
        query += " ORDER BY (p.alert_quantity - pw.qty) DESC, p.name"
        
        try:
            logger.debug(f"查询低库存产品: warehouse_id={warehouse_id}")
            results = self._execute_query(query, tuple(params) if params else None)
            logger.info(f"查询到 {len(results)} 个低库存产品")
            return results
        except Exception as e:
            logger.error(f"查询低库存产品失败: {e}")
            raise
    
    def get_product_details(self, product_id: int) -> Dict[str, Any]:
        """获取产品详细信息
        
        Args:
            product_id: 产品ID
            
        Returns:
            产品详细信息
        """
        query = """
            SELECT 
                p.id,
                p.name,
                p.code,
                p.Type as type,
                p.brand_id,
                b.name as brand_name,
                p.category_id,
                c.name as category_name,
                p.unit_id,
                u.name as unit_name,
                p.alert_quantity,
                p.is_variant,
                p.is_batch,
                p.is_imei,
                p.cost,
                p.price,
                p.note,
                p.created_at
            FROM products p
            LEFT JOIN brands b ON p.brand_id = b.id
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN units u ON p.unit_id = u.id
            WHERE p.id = %s
                AND p.deleted_at IS NULL
        """
        
        try:
            logger.debug(f"查询产品详情: product_id={product_id}")
            results = self._execute_query(query, (product_id,))
            if results:
                logger.info(f"查询到产品: {results[0].get('name')}")
                return results[0]
            else:
                logger.warning(f"产品不存在: product_id={product_id}")
                return {}
        except Exception as e:
            logger.error(f"查询产品详情失败: {e}")
            raise
    
    def get_warehouses(self, is_active: Optional[bool] = None) -> List[Dict[str, Any]]:
        """获取仓库列表
        
        Args:
            is_active: 是否只查询活跃仓库（可选）
            
        Returns:
            仓库列表
        """
        query = """
            SELECT 
                id,
                name,
                phone,
                email,
                address,
                is_active,
                created_at
            FROM warehouses
            WHERE deleted_at IS NULL
        """
        
        params = []
        
        if is_active is not None:
            query += " AND is_active = %s"
            params.append(1 if is_active else 0)
        
        query += " ORDER BY name"
        
        try:
            logger.debug(f"查询仓库列表: is_active={is_active}")
            results = self._execute_query(query, tuple(params) if params else None)
            logger.info(f"查询到 {len(results)} 个仓库")
            return results
        except Exception as e:
            logger.error(f"查询仓库列表失败: {e}")
            raise
    
    def get_sales_data(
        self,
        product_id: Optional[int] = None,
        warehouse_id: Optional[int] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """获取销售数据
        
        Args:
            product_id: 产品ID（可选）
            warehouse_id: 仓库ID（可选）
            start_date: 开始日期（可选）
            end_date: 结束日期（可选）
            limit: 返回记录数限制
            
        Returns:
            销售数据列表
        """
        query = """
            SELECT 
                s.id as sale_id,
                s.date as sale_date,
                s.warehouse_id,
                w.name as warehouse_name,
                sp.product_id,
                p.name as product_name,
                p.code as product_code,
                sp.product_variant_id as variant_id,
                pv.name as variant_name,
                sp.qty,
                sp.price,
                sp.total
            FROM sales s
            INNER JOIN sale_products sp ON s.id = sp.sale_id
            INNER JOIN products p ON sp.product_id = p.id
            INNER JOIN warehouses w ON s.warehouse_id = w.id
            LEFT JOIN product_variants pv ON sp.product_variant_id = pv.id
            WHERE s.deleted_at IS NULL
                AND p.deleted_at IS NULL
        """
        
        params = []
        
        if product_id:
            query += " AND sp.product_id = %s"
            params.append(product_id)
        
        if warehouse_id:
            query += " AND s.warehouse_id = %s"
            params.append(warehouse_id)
        
        if start_date:
            query += " AND s.date >= %s"
            params.append(start_date)
        
        if end_date:
            query += " AND s.date <= %s"
            params.append(end_date)
        
        query += " ORDER BY s.date DESC"
        query += f" LIMIT {limit}"
        
        try:
            logger.debug(f"查询销售数据: product_id={product_id}, warehouse_id={warehouse_id}")
            results = self._execute_query(query, tuple(params) if params else None)
            logger.info(f"查询到 {len(results)} 条销售记录")
            return results
        except Exception as e:
            logger.error(f"查询销售数据失败: {e}")
            raise
    
    def get_purchase_history(
        self,
        product_id: Optional[int] = None,
        supplier_id: Optional[int] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """获取采购历史
        
        Args:
            product_id: 产品ID（可选）
            supplier_id: 供应商ID（可选）
            limit: 返回记录数限制
            
        Returns:
            采购历史列表
        """
        query = """
            SELECT 
                pu.id as purchase_id,
                pu.date as purchase_date,
                pu.supplier_id,
                s.name as supplier_name,
                pu.warehouse_id,
                w.name as warehouse_name,
                pp.product_id,
                p.name as product_name,
                p.code as product_code,
                pp.product_variant_id as variant_id,
                pv.name as variant_name,
                pp.qty,
                pp.cost,
                pp.total
            FROM purchases pu
            INNER JOIN purchase_products pp ON pu.id = pp.purchase_id
            INNER JOIN products p ON pp.product_id = p.id
            INNER JOIN warehouses w ON pu.warehouse_id = w.id
            LEFT JOIN suppliers s ON pu.supplier_id = s.id
            LEFT JOIN product_variants pv ON pp.product_variant_id = pv.id
            WHERE pu.deleted_at IS NULL
                AND p.deleted_at IS NULL
        """
        
        params = []
        
        if product_id:
            query += " AND pp.product_id = %s"
            params.append(product_id)
        
        if supplier_id:
            query += " AND pu.supplier_id = %s"
            params.append(supplier_id)
        
        query += " ORDER BY pu.date DESC"
        query += f" LIMIT {limit}"
        
        try:
            logger.debug(f"查询采购历史: product_id={product_id}, supplier_id={supplier_id}")
            results = self._execute_query(query, tuple(params) if params else None)
            logger.info(f"查询到 {len(results)} 条采购记录")
            return results
        except Exception as e:
            logger.error(f"查询采购历史失败: {e}")
            raise


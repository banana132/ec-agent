<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use App\Models\Product;
use App\Models\Warehouse;
use App\Models\Product_Warehouse;
use Illuminate\Support\Facades\DB;

/**
 * Agent库存查询控制器
 * 
 * 为AI Agent提供库存查询API
 */
class AgentInventoryController extends Controller
{
    /**
     * 获取指定仓库的库存信息
     * 
     * @param Request $request
     * @param int $warehouse_id
     * @return \Illuminate\Http\JsonResponse
     */
    public function getWarehouseInventory(Request $request, $warehouse_id)
    {
        try {
            $warehouse = Warehouse::findOrFail($warehouse_id);
            $product_id = $request->query('product_id');
            
            $query = Product_Warehouse::where('warehouse_id', $warehouse_id)
                ->join('products', 'product_warehouse.product_id', '=', 'products.id')
                ->select(
                    'product_warehouse.*',
                    'products.name as product_name',
                    'products.code as product_code',
                    'products.alert_quantity',
                    'products.is_variant',
                    'products.is_batch',
                    'products.is_imei'
                );
            
            if ($product_id) {
                $query->where('product_warehouse.product_id', $product_id);
            }
            
            $inventories = $query->get();
            
            return response()->json([
                'success' => true,
                'warehouse' => [
                    'id' => $warehouse->id,
                    'name' => $warehouse->name
                ],
                'inventories' => $inventories
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
    
    /**
     * 获取某产品在所有仓库的库存分布
     * 
     * @param int $product_id
     * @return \Illuminate\Http\JsonResponse
     */
    public function getProductInventory($product_id)
    {
        try {
            $product = Product::findOrFail($product_id);
            
            $inventories = Product_Warehouse::where('product_warehouse.product_id', $product_id)
                ->join('warehouses', 'product_warehouse.warehouse_id', '=', 'warehouses.id')
                ->where('warehouses.is_active', true)
                ->select(
                    'product_warehouse.*',
                    'warehouses.name as warehouse_name'
                )
                ->get();
            
            return response()->json([
                'success' => true,
                'product' => [
                    'id' => $product->id,
                    'name' => $product->name,
                    'code' => $product->code,
                    'alert_quantity' => $product->alert_quantity,
                    'is_variant' => $product->is_variant,
                    'is_batch' => $product->is_batch,
                    'is_imei' => $product->is_imei
                ],
                'inventories' => $inventories
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
    
    /**
     * 获取低库存产品列表
     * 
     * @param Request $request
     * @return \Illuminate\Http\JsonResponse
     */
    public function getLowStockProducts(Request $request)
    {
        try {
            $warehouse_id = $request->query('warehouse_id');
            
            $query = Product_Warehouse::join('products', 'product_warehouse.product_id', '=', 'products.id')
                ->join('warehouses', 'product_warehouse.warehouse_id', '=', 'warehouses.id')
                ->where('warehouses.is_active', true)
                ->whereRaw('product_warehouse.qty <= products.alert_quantity')
                ->select(
                    'product_warehouse.*',
                    'products.name as product_name',
                    'products.code as product_code',
                    'products.alert_quantity',
                    'warehouses.name as warehouse_name'
                );
            
            if ($warehouse_id) {
                $query->where('product_warehouse.warehouse_id', $warehouse_id);
            }
            
            $low_stock_products = $query->get();
            
            return response()->json([
                'success' => true,
                'count' => $low_stock_products->count(),
                'products' => $low_stock_products
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
}


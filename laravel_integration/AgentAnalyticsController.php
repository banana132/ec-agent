<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use App\Models\Product;
use App\Models\Sale;
use App\Models\Product_Sale;
use App\Models\Warehouse;
use App\Models\Product_Warehouse;
use Illuminate\Support\Facades\DB;
use Carbon\Carbon;

/**
 * Agent数据分析控制器
 * 
 * 为AI Agent提供销售趋势、库存健康度等分析API
 */
class AgentAnalyticsController extends Controller
{
    /**
     * 获取销售趋势分析
     * 
     * @param Request $request
     * @return \Illuminate\Http\JsonResponse
     */
    public function getSalesTrend(Request $request)
    {
        try {
            $product_id = $request->query('product_id');
            $warehouse_id = $request->query('warehouse_id');
            $days = $request->query('days', 30);
            
            $start_date = Carbon::now()->subDays($days)->startOfDay();
            
            $query = Product_Sale::join('sales', 'product_sales.sale_id', '=', 'sales.id')
                ->where('product_sales.product_id', $product_id)
                ->where('sales.created_at', '>=', $start_date)
                ->where('sales.sale_status', 1); // 已完成的销售
            
            if ($warehouse_id) {
                $query->where('sales.warehouse_id', $warehouse_id);
            }
            
            $total_qty = $query->sum('product_sales.qty');
            $avg_daily_sales = $total_qty / $days;
            
            // 计算趋势（比较前半段和后半段）
            $mid_date = Carbon::now()->subDays($days / 2);
            $first_half = Product_Sale::join('sales', 'product_sales.sale_id', '=', 'sales.id')
                ->where('product_sales.product_id', $product_id)
                ->where('sales.created_at', '>=', $start_date)
                ->where('sales.created_at', '<', $mid_date)
                ->where('sales.sale_status', 1)
                ->sum('product_sales.qty');
            
            $second_half = Product_Sale::join('sales', 'product_sales.sale_id', '=', 'sales.id')
                ->where('product_sales.product_id', $product_id)
                ->where('sales.created_at', '>=', $mid_date)
                ->where('sales.sale_status', 1)
                ->sum('product_sales.qty');
            
            $first_half_avg = $first_half / ($days / 2);
            $second_half_avg = $second_half / ($days / 2);
            
            if ($second_half_avg > $first_half_avg * 1.1) {
                $trend = 'increasing';
            } elseif ($second_half_avg < $first_half_avg * 0.9) {
                $trend = 'decreasing';
            } else {
                $trend = 'stable';
            }
            
            $growth_rate = $first_half_avg > 0 ? (($second_half_avg - $first_half_avg) / $first_half_avg) * 100 : 0;
            
            return response()->json([
                'success' => true,
                'product_id' => $product_id,
                'warehouse_id' => $warehouse_id,
                'period_days' => $days,
                'total_sales_qty' => $total_qty,
                'avg_daily_sales' => round($avg_daily_sales, 2),
                'trend' => $trend,
                'growth_rate' => round($growth_rate, 2)
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
    
    /**
     * 获取销售数据明细
     * 
     * @param Request $request
     * @return \Illuminate\Http\JsonResponse
     */
    public function getSalesData(Request $request)
    {
        try {
            $product_id = $request->query('product_id');
            $warehouse_id = $request->query('warehouse_id');
            $days = $request->query('days', 30);
            
            $start_date = Carbon::now()->subDays($days)->startOfDay();
            
            $query = Product_Sale::join('sales', 'product_sales.sale_id', '=', 'sales.id')
                ->where('product_sales.product_id', $product_id)
                ->where('sales.created_at', '>=', $start_date)
                ->where('sales.sale_status', 1);
            
            if ($warehouse_id) {
                $query->where('sales.warehouse_id', $warehouse_id);
            }
            
            $sales_data = $query->select(
                DB::raw('DATE(sales.created_at) as date'),
                DB::raw('SUM(product_sales.qty) as qty_sold'),
                DB::raw('SUM(product_sales.total) as total_amount')
            )
            ->groupBy('date')
            ->orderBy('date')
            ->get();
            
            return response()->json([
                'success' => true,
                'product_id' => $product_id,
                'warehouse_id' => $warehouse_id,
                'data' => $sales_data
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
    
    /**
     * 分析库存健康度
     * 
     * @param Request $request
     * @return \Illuminate\Http\JsonResponse
     */
    public function getInventoryHealth(Request $request)
    {
        try {
            $warehouse_id = $request->query('warehouse_id');
            
            $query = Product_Warehouse::join('products', 'product_warehouse.product_id', '=', 'products.id');
            
            if ($warehouse_id) {
                $query->where('product_warehouse.warehouse_id', $warehouse_id);
            }
            
            $total_products = $query->count();
            $out_of_stock = (clone $query)->where('product_warehouse.qty', '=', 0)->count();
            $low_stock = (clone $query)->whereRaw('product_warehouse.qty > 0 AND product_warehouse.qty <= products.alert_quantity')->count();
            
            $stockout_rate = $total_products > 0 ? ($out_of_stock / $total_products) * 100 : 0;
            $health_score = 100 - $stockout_rate - (($low_stock / max($total_products, 1)) * 100 * 0.5);
            
            return response()->json([
                'success' => true,
                'warehouse_id' => $warehouse_id,
                'total_products' => $total_products,
                'out_of_stock_count' => $out_of_stock,
                'low_stock_count' => $low_stock,
                'healthy_stock_count' => $total_products - $out_of_stock - $low_stock,
                'stockout_rate' => round($stockout_rate, 2),
                'health_score' => round($health_score, 2)
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
    
    /**
     * 仓库对比分析
     * 
     * @return \Illuminate\Http\JsonResponse
     */
    public function getWarehouseComparison()
    {
        try {
            $warehouses = Warehouse::where('is_active', true)->get();
            $comparison = [];
            
            foreach ($warehouses as $warehouse) {
                $total_products = Product_Warehouse::where('warehouse_id', $warehouse->id)->count();
                $out_of_stock = Product_Warehouse::join('products', 'product_warehouse.product_id', '=', 'products.id')
                    ->where('product_warehouse.warehouse_id', $warehouse->id)
                    ->where('product_warehouse.qty', '=', 0)
                    ->count();
                
                $stockout_rate = $total_products > 0 ? ($out_of_stock / $total_products) * 100 : 0;
                
                // 获取最近30天销售额
                $total_sales = Sale::where('warehouse_id', $warehouse->id)
                    ->where('created_at', '>=', Carbon::now()->subDays(30))
                    ->where('sale_status', 1)
                    ->sum('grand_total');
                
                $comparison[] = [
                    'warehouse_id' => $warehouse->id,
                    'warehouse_name' => $warehouse->name,
                    'total_sales_amount' => round($total_sales, 2),
                    'stockout_rate' => round($stockout_rate, 2),
                    'total_products' => $total_products
                ];
            }
            
            return response()->json([
                'success' => true,
                'warehouses' => $comparison
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
}


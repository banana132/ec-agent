# Laravel集成指南

本目录包含需要添加到POSPro Laravel项目中的控制器和路由代码。

## 文件说明

- `AgentInventoryController.php` - 库存查询控制器
- `AgentAnalyticsController.php` - 数据分析控制器
- `agent_routes.php` - API路由定义
- `README.md` - 本文件

## 集成步骤

### 1. 创建控制器

将控制器文件复制到POSPro项目：

```bash
cp AgentInventoryController.php pospro/app/Http/Controllers/
cp AgentAnalyticsController.php pospro/app/Http/Controllers/
```

### 2. 添加路由

打开 `pospro/routes/api.php`，在文件末尾添加 `agent_routes.php` 中的路由定义。

### 3. 生成API Token

Agent需要使用Laravel Sanctum进行认证。为Agent创建一个API Token：

```php
// 在Laravel Tinker中执行
$user = User::find(1); // 或其他管理员用户
$token = $user->createToken('agent-token')->plainTextToken;
echo $token;
```

将生成的token保存到 `ec-assistant/.env` 文件的 `POSPRO_API_TOKEN` 配置项中。

### 4. 创建其他必要的控制器（可选）

根据需要，您可能还需要创建以下控制器：

#### AgentProductController.php

```php
<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use App\Models\Product;
use App\Models\Product_Supplier;
use App\Models\Supplier;

class AgentProductController extends Controller
{
    public function getProductDetails($product_id)
    {
        try {
            $product = Product::with('category', 'brand', 'unit')->findOrFail($product_id);
            
            return response()->json([
                'success' => true,
                'product' => $product
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
    
    public function getSuppliers($product_id)
    {
        try {
            $suppliers = Product_Supplier::where('product_id', $product_id)
                ->join('suppliers', 'product_supplier.supplier_id', '=', 'suppliers.id')
                ->select('suppliers.*')
                ->get();
            
            return response()->json([
                'success' => true,
                'suppliers' => $suppliers
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
}
```

#### AgentTransferController.php

```php
<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use App\Models\Transfer;
use App\Models\ProductTransfer;
use App\Models\Product;
use App\Models\Warehouse;
use Carbon\Carbon;

class AgentTransferController extends Controller
{
    public function getHistory(Request $request)
    {
        try {
            $from_warehouse_id = $request->query('from_warehouse_id');
            $to_warehouse_id = $request->query('to_warehouse_id');
            $days = $request->query('days', 30);
            
            $query = Transfer::with(['fromWarehouse', 'toWarehouse'])
                ->where('created_at', '>=', Carbon::now()->subDays($days));
            
            if ($from_warehouse_id) {
                $query->where('from_warehouse_id', $from_warehouse_id);
            }
            if ($to_warehouse_id) {
                $query->where('to_warehouse_id', $to_warehouse_id);
            }
            
            $transfers = $query->get();
            
            return response()->json([
                'success' => true,
                'transfers' => $transfers
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
    
    public function estimateCost(Request $request)
    {
        try {
            $from_warehouse_id = $request->input('from_warehouse_id');
            $to_warehouse_id = $request->input('to_warehouse_id');
            $product_id = $request->input('product_id');
            $qty = $request->input('qty');
            
            $product = Product::findOrFail($product_id);
            
            // 简化的成本估算
            $product_cost = $product->cost * $qty;
            $shipping_cost = $product_cost * 0.1; // 假设运输成本为产品成本的10%
            $total_cost = $product_cost + $shipping_cost;
            
            return response()->json([
                'success' => true,
                'product_cost' => round($product_cost, 2),
                'shipping_cost' => round($shipping_cost, 2),
                'total_cost' => round($total_cost, 2),
                'qty' => $qty
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
}
```

#### AgentPurchaseController.php

```php
<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use App\Models\Purchase;
use Carbon\Carbon;

class AgentPurchaseController extends Controller
{
    public function getHistory(Request $request)
    {
        try {
            $product_id = $request->query('product_id');
            $supplier_id = $request->query('supplier_id');
            $warehouse_id = $request->query('warehouse_id');
            $days = $request->query('days', 90);
            
            $query = Purchase::with(['supplier', 'warehouse'])
                ->where('created_at', '>=', Carbon::now()->subDays($days));
            
            if ($warehouse_id) {
                $query->where('warehouse_id', $warehouse_id);
            }
            if ($supplier_id) {
                $query->where('supplier_id', $supplier_id);
            }
            
            $purchases = $query->get();
            
            return response()->json([
                'success' => true,
                'purchases' => $purchases
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
}
```

#### AgentGeneralController.php

```php
<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use App\Models\Warehouse;
use App\Models\Supplier;

class AgentGeneralController extends Controller
{
    public function getWarehouses(Request $request)
    {
        try {
            $active_only = $request->query('active_only', true);
            
            $query = Warehouse::query();
            if ($active_only) {
                $query->where('is_active', true);
            }
            
            $warehouses = $query->get();
            
            return response()->json([
                'success' => true,
                'warehouses' => $warehouses
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
    
    public function getSuppliers()
    {
        try {
            $suppliers = Supplier::where('is_active', true)->get();
            
            return response()->json([
                'success' => true,
                'suppliers' => $suppliers
            ]);
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
}
```

### 5. 测试API

使用curl或Postman测试API端点：

```bash
# 测试库存查询
curl -H "Authorization: Bearer YOUR_TOKEN" \
     http://localhost:8000/api/agent/inventory/warehouse/1

# 测试销售趋势
curl -H "Authorization: Bearer YOUR_TOKEN" \
     "http://localhost:8000/api/agent/analytics/sales-trend?product_id=1&days=30"
```

## 注意事项

1. **认证**: 所有Agent API都需要Laravel Sanctum认证
2. **权限**: 确保API Token对应的用户有足够的权限访问库存和销售数据
3. **性能**: 对于大量数据的查询，考虑添加缓存或分页
4. **错误处理**: 生产环境中应该记录详细的错误日志
5. **安全**: API Token应该妥善保管，不要提交到代码仓库

## 数据库要求

Agent API依赖以下数据表：
- `products` - 产品表
- `warehouses` - 仓库表
- `product_warehouse` - 产品库存表
- `sales` / `product_sales` - 销售表
- `transfers` / `product_transfer` - 调货表
- `purchases` / `product_purchases` - 采购表
- `suppliers` - 供应商表

确保这些表存在且结构正确。


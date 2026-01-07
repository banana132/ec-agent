<?php

/**
 * Agent专用API路由
 * 
 * 将此文件的内容添加到 routes/api.php 中
 */

// Agent专用API端点
Route::prefix('agent')->middleware(['auth:sanctum'])->group(function () {
    
    // 库存查询
    Route::get('/inventory/warehouse/{warehouse_id}', 'AgentInventoryController@getWarehouseInventory');
    Route::get('/inventory/product/{product_id}', 'AgentInventoryController@getProductInventory');
    Route::get('/inventory/low-stock', 'AgentInventoryController@getLowStockProducts');
    
    // 产品信息
    Route::get('/products/{product_id}', 'AgentProductController@getProductDetails');
    Route::get('/products/{product_id}/suppliers', 'AgentProductController@getSuppliers');
    
    // 调货相关
    Route::get('/transfers/history', 'AgentTransferController@getHistory');
    Route::post('/transfers/estimate-cost', 'AgentTransferController@estimateCost');
    
    // 采购相关
    Route::get('/purchases/history', 'AgentPurchaseController@getHistory');
    
    // 数据分析
    Route::get('/analytics/sales-trend', 'AgentAnalyticsController@getSalesTrend');
    Route::get('/analytics/sales-data', 'AgentAnalyticsController@getSalesData');
    Route::get('/analytics/inventory-health', 'AgentAnalyticsController@getInventoryHealth');
    Route::get('/analytics/warehouse-comparison', 'AgentAnalyticsController@getWarehouseComparison');
    
    // 通用查询
    Route::get('/warehouses', 'AgentGeneralController@getWarehouses');
    Route::get('/suppliers', 'AgentGeneralController@getSuppliers');
});


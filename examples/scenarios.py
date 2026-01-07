"""场景测试

模拟实际业务场景的Agent使用
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.agent.inventory_agent import InventoryAgent
from src.utils.config import load_config
from src.utils.logger import setup_logger


def scenario_1_urgent_stockout(agent: InventoryAgent):
    """场景1：紧急缺货处理
    
    某热销产品在A仓库即将缺货，需要快速识别并提供调货或补货方案
    """
    print("\n" + "=" * 80)
    print("场景1：紧急缺货处理")
    print("=" * 80)
    print("\n背景：仓库A的iPhone 15 Pro即将缺货，当前仅剩15件，日均销售7件")
    print("\n问题：如何快速解决这个问题？\n")
    
    query = """
    仓库A的iPhone 15 Pro库存告急！
    - 当前库存：15件
    - 日均销售：7件/天
    - 预计2天内缺货
    
    请立即：
    1. 评估紧急程度
    2. 检查其他仓库是否有库存可以调货
    3. 如果没有，建议紧急补货
    4. 给出具体的执行方案和时间表
    """
    
    result = agent.analyze(query)
    if result['success']:
        print("Agent分析：")
        print(result['output'])
    else:
        print(f"错误: {result['error']}")


def scenario_2_warehouse_optimization(agent: InventoryAgent):
    """场景2：仓库库存优化
    
    对整体库存进行优化，识别不平衡情况并提供调货建议
    """
    print("\n" + "=" * 80)
    print("场景2：仓库库存优化")
    print("=" * 80)
    print("\n背景：需要对所有仓库进行库存优化，减少库存不平衡")
    print("\n目标：\n")
    print("1. 识别库存过剩和紧缺的仓库")
    print("2. 生成调货建议")
    print("3. 估算调货成本\n")
    
    query = """
    请帮我分析所有仓库的库存状况：
    1. 找出哪些仓库库存过剩（库存天数>30天）
    2. 找出哪些仓库库存紧张（库存天数<7天）
    3. 对于相同产品，生成从过剩仓库到紧缺仓库的调货建议
    4. 按优先级排序，先处理最紧急的
    5. 估算总的调货成本
    """
    
    result = agent.analyze(query)
    if result['success']:
        print("优化方案：")
        print(result['output'])
    else:
        print(f"错误: {result['error']}")


def scenario_3_weekly_planning(agent: InventoryAgent):
    """场景3：周度库存计划
    
    每周定期生成库存补货计划
    """
    print("\n" + "=" * 80)
    print("场景3：周度库存计划")
    print("=" * 80)
    print("\n背景：每周一需要生成本周的补货计划")
    print("\n要求：\n")
    print("1. 分析所有产品的库存状况")
    print("2. 预测未来7天的需求")
    print("3. 生成补货清单\n")
    
    query = """
    现在是周一，请为本周制定补货计划：
    
    1. 检查所有仓库的库存
    2. 分析过去30天的销售趋势
    3. 预测未来7天的需求
    4. 列出需要补货的产品，包括：
       - 紧急程度（critical/high/medium/low）
       - 建议补货量
       - 估算成本
       - 建议的供应商
    5. 按紧急程度排序
    6. 计算总成本
    """
    
    result = agent.analyze(query)
    if result['success']:
        print("本周补货计划：")
        print(result['output'])
    else:
        print(f"错误: {result['error']}")


def scenario_4_performance_review(agent: InventoryAgent):
    """场景4：仓库表现评估
    
    评估各仓库的库存管理表现
    """
    print("\n" + "=" * 80)
    print("场景4：仓库表现评估")
    print("=" * 80)
    print("\n背景：月度仓库表现评估")
    print("\n评估内容：\n")
    print("1. 销售额")
    print("2. 缺货率")
    print("3. 库存周转率")
    print("4. 调货频率\n")
    
    result = agent.compare_warehouses()
    if result['success']:
        print("仓库表现报告：")
        print(result['output'])
    else:
        print(f"错误: {result['error']}")


def scenario_5_product_analysis(agent: InventoryAgent):
    """场景5：单品深度分析
    
    对特定产品进行全面分析
    """
    print("\n" + "=" * 80)
    print("场景5：单品深度分析")
    print("=" * 80)
    print("\n背景：新品iPhone 15 Pro上市3个月，需要全面评估")
    print()
    
    product_id = 123  # 替换为实际产品ID
    
    query = f"""
    请全面分析产品ID {product_id}（iPhone 15 Pro）的情况：
    
    1. 各仓库库存分布
    2. 过去30天销售趋势
    3. 哪些仓库卖得好，哪些卖得差
    4. 是否存在库存不平衡
    5. 是否需要调货或补货
    6. 未来7天需求预测
    7. 库存优化建议
    """
    
    result = agent.analyze(query)
    if result['success']:
        print("产品分析报告：")
        print(result['output'])
    else:
        print(f"错误: {result['error']}")


def main():
    """运行所有场景"""
    # 加载配置
    config = load_config()
    setup_logger(verbose=config.ENABLE_VERBOSE)
    
    print("=" * 80)
    print("POSPro 智能库存管理Agent - 场景测试")
    print("=" * 80)
    
    # 初始化Agent
    print("\n正在初始化Agent...")
    agent = InventoryAgent(
        laravel_api_url=config.POSPRO_API_URL,
        laravel_api_token=config.POSPRO_API_TOKEN,
        llm_model=config.LLM_MODEL,
        verbose=config.ENABLE_VERBOSE
    )
    print("Agent初始化完成！\n")
    
    # 运行场景
    try:
        scenario_1_urgent_stockout(agent)
        agent.clear_memory()
        
        scenario_2_warehouse_optimization(agent)
        agent.clear_memory()
        
        scenario_3_weekly_planning(agent)
        agent.clear_memory()
        
        scenario_4_performance_review(agent)
        agent.clear_memory()
        
        scenario_5_product_analysis(agent)
        agent.clear_memory()
        
    except KeyboardInterrupt:
        print("\n\n用户中断")
    except Exception as e:
        print(f"\n\n错误: {e}")
    
    print("\n" + "=" * 80)
    print("场景测试完成！")
    print("=" * 80)


if __name__ == "__main__":
    main()


"""基本使用示例

演示如何使用InventoryAgent进行库存管理
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.agent.inventory_agent import InventoryAgent
from src.utils.config import load_config
from src.utils.logger import setup_logger


def main():
    """主函数"""
    # 加载配置
    config = load_config()
    
    # 设置日志
    setup_logger(verbose=config.ENABLE_VERBOSE)
    
    print("=" * 80)
    print("POSPro 智能库存管理Agent - 基本示例")
    print("=" * 80)
    print()
    
    # 初始化Agent
    print("正在初始化Agent...")
    agent = InventoryAgent(
        laravel_api_url=config.POSPRO_API_URL,
        laravel_api_token=config.POSPRO_API_TOKEN,
        llm_model=config.LLM_MODEL,
        temperature=config.LLM_TEMPERATURE,
        max_iterations=config.MAX_ITERATIONS,
        verbose=config.ENABLE_VERBOSE
    )
    print("Agent初始化完成！")
    print()
    
    # 示例1：自然语言查询
    print("-" * 80)
    print("示例1：自然语言查询")
    print("-" * 80)
    query = "帮我看看仓库1的iPhone 15库存情况"
    print(f"查询: {query}")
    print()
    result = agent.analyze(query)
    if result['success']:
        print("分析结果：")
        print(result['output'])
    else:
        print(f"错误: {result.get('error')}")
    print()
    
    # 示例2：生成调货建议
    print("-" * 80)
    print("示例2：生成调货建议")
    print("-" * 80)
    print("正在分析调货机会...")
    result = agent.suggest_transfers()
    if result['success']:
        print("调货建议：")
        print(result['output'])
    else:
        print(f"错误: {result.get('error')}")
    print()
    
    # 示例3：生成补货建议
    print("-" * 80)
    print("示例3：生成补货建议")
    print("-" * 80)
    print("正在分析补货需求...")
    result = agent.suggest_restocks()
    if result['success']:
        print("补货建议：")
        print(result['output'])
    else:
        print(f"错误: {result.get('error')}")
    print()
    
    # 示例4：库存健康检查
    print("-" * 80)
    print("示例4：库存健康检查")
    print("-" * 80)
    print("正在检查库存健康状况...")
    result = agent.health_check()
    if result['success']:
        print("健康检查报告：")
        print(result['output'])
    else:
        print(f"错误: {result.get('error')}")
    print()
    
    # 示例5：分析特定产品
    print("-" * 80)
    print("示例5：分析特定产品")
    print("-" * 80)
    product_id = 123  # 替换为实际的产品ID
    print(f"正在分析产品ID {product_id}...")
    result = agent.analyze_product(product_id)
    if result['success']:
        print("产品分析：")
        print(result['output'])
    else:
        print(f"错误: {result.get('error')}")
    print()
    
    # 示例6：对话模式
    print("-" * 80)
    print("示例6：对话模式（连续交互）")
    print("-" * 80)
    queries = [
        "帮我看看哪些产品库存不足",
        "对于这些产品，有哪些可以通过调货解决？",
        "帮我估算一下调货成本"
    ]
    for query in queries:
        print(f"用户: {query}")
        result = agent.analyze(query)
        if result['success']:
            print(f"Agent: {result['output']}")
        else:
            print(f"错误: {result.get('error')}")
        print()
    
    # 清空记忆
    agent.clear_memory()
    print("对话记忆已清空")
    print()
    
    print("=" * 80)
    print("示例演示完成！")
    print("=" * 80)


if __name__ == "__main__":
    main()


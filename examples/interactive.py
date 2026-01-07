"""交互式Agent

提供命令行交互界面，可以与Agent进行对话
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.agent.inventory_agent import InventoryAgent
from src.utils.config import load_config
from src.utils.logger import setup_logger


def print_help():
    """打印帮助信息"""
    print("""
可用命令：
  help              - 显示此帮助信息
  clear             - 清空对话记忆
  transfers [id]    - 生成调货建议（可选指定产品ID）
  restocks [id]     - 生成补货建议（可选指定仓库ID）
  health [id]       - 库存健康检查（可选指定仓库ID）
  product <id>      - 分析特定产品
  compare           - 对比仓库表现
  quit/exit         - 退出程序
  
或者直接输入任何问题，Agent会尝试回答。

示例问题：
  - 帮我看看仓库1的iPhone 15库存情况
  - 哪些产品需要补货？
  - 分析一下上海仓的库存健康状况
  - 有没有可以调货的机会？
""")


def main():
    """主函数"""
    # 加载配置
    config = load_config()
    setup_logger(verbose=False)  # 交互模式下关闭详细日志
    
    print("=" * 80)
    print("POSPro 智能库存管理Agent - 交互模式")
    print("=" * 80)
    print("\n正在初始化Agent...")
    
    # 初始化Agent
    try:
        agent = InventoryAgent(
            laravel_api_url=config.POSPRO_API_URL,
            laravel_api_token=config.POSPRO_API_TOKEN,
            llm_model=config.LLM_MODEL,
            verbose=False
        )
        print("Agent初始化完成！")
        print("\n输入 'help' 查看帮助，输入 'quit' 退出")
        print("=" * 80)
    except Exception as e:
        print(f"\n错误: 无法初始化Agent - {e}")
        print("\n请检查：")
        print("1. .env文件是否配置正确")
        print("2. POSPro API是否可访问")
        print("3. API Token是否有效")
        return
    
    # 交互循环
    while True:
        try:
            print()
            user_input = input("您: ").strip()
            
            if not user_input:
                continue
            
            # 处理命令
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n再见！")
                break
            
            elif user_input.lower() == 'help':
                print_help()
                continue
            
            elif user_input.lower() == 'clear':
                agent.clear_memory()
                print("\n✓ 对话记忆已清空")
                continue
            
            elif user_input.lower().startswith('transfers'):
                parts = user_input.split()
                product_id = int(parts[1]) if len(parts) > 1 else None
                print("\nAgent: 正在分析调货机会...")
                result = agent.suggest_transfers(product_id)
            
            elif user_input.lower().startswith('restocks'):
                parts = user_input.split()
                warehouse_id = int(parts[1]) if len(parts) > 1 else None
                print("\nAgent: 正在分析补货需求...")
                result = agent.suggest_restocks(warehouse_id)
            
            elif user_input.lower().startswith('health'):
                parts = user_input.split()
                warehouse_id = int(parts[1]) if len(parts) > 1 else None
                print("\nAgent: 正在检查库存健康状况...")
                result = agent.health_check(warehouse_id)
            
            elif user_input.lower().startswith('product'):
                parts = user_input.split()
                if len(parts) < 2:
                    print("\nAgent: 请指定产品ID，例如: product 123")
                    continue
                product_id = int(parts[1])
                print(f"\nAgent: 正在分析产品ID {product_id}...")
                result = agent.analyze_product(product_id)
            
            elif user_input.lower() == 'compare':
                print("\nAgent: 正在对比仓库表现...")
                result = agent.compare_warehouses()
            
            else:
                # 自由对话
                print("\nAgent: 让我想想...")
                result = agent.analyze(user_input)
            
            # 显示结果
            if result['success']:
                print(f"\nAgent: {result['output']}")
            else:
                print(f"\nAgent: 抱歉，遇到了错误 - {result.get('error')}")
        
        except KeyboardInterrupt:
            print("\n\n再见！")
            break
        except ValueError as e:
            print(f"\n错误: 无效的参数 - {e}")
        except Exception as e:
            print(f"\n错误: {e}")


if __name__ == "__main__":
    main()


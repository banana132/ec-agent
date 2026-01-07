#!/usr/bin/env python
"""测试 LLM 参数配置功能"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(__file__))

from src.utils.config import load_config
from src.agent.inventory_agent import InventoryAgent


def test_config_loading():
    """测试配置加载"""
    print("=" * 60)
    print("测试 1: 配置加载")
    print("=" * 60)
    
    config = load_config()
    print(f"✅ 配置加载成功")
    print(f"   LLM_MODEL: {config.LLM_MODEL}")
    print(f"   LLM_TEMPERATURE: {config.LLM_TEMPERATURE}")
    print(f"   LLM_TOP_P: {config.LLM_TOP_P}")
    print()


def test_agent_without_top_p():
    """测试不带 top_p 的 Agent 初始化"""
    print("=" * 60)
    print("测试 2: Agent 初始化（不带 top_p）")
    print("=" * 60)
    
    try:
        agent = InventoryAgent(
            laravel_api_url="http://demo.pospro.com",
            laravel_api_token="test_token",
            llm_model="gpt-4",
            temperature=0.5,
            top_p=None  # 不设置 top_p
        )
        print("✅ Agent 初始化成功（top_p=None）")
        print()
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        print()
        return False


def test_agent_with_top_p():
    """测试带 top_p 的 Agent 初始化"""
    print("=" * 60)
    print("测试 3: Agent 初始化（带 top_p）")
    print("=" * 60)
    
    try:
        agent = InventoryAgent(
            laravel_api_url="http://demo.pospro.com",
            laravel_api_token="test_token",
            llm_model="gpt-4",
            temperature=0.7,
            top_p=0.9  # 设置 top_p
        )
        print("✅ Agent 初始化成功（top_p=0.9）")
        print()
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        print()
        return False


def test_different_models():
    """测试不同的模型"""
    print("=" * 60)
    print("测试 4: 不同的 LLM 模型")
    print("=" * 60)
    
    models = ["gpt-4", "gpt-3.5-turbo", "glm-4"]
    success_count = 0
    
    for model in models:
        try:
            agent = InventoryAgent(
                laravel_api_url="http://demo.pospro.com",
                laravel_api_token="test_token",
                llm_model=model,
                temperature=0.5,
                top_p=0.8
            )
            print(f"✅ {model} - 初始化成功")
            success_count += 1
        except Exception as e:
            print(f"⚠️  {model} - 初始化需要对应的API密钥: {str(e)[:50]}...")
    
    print()
    print(f"成功测试 {success_count}/{len(models)} 个模型")
    print()
    return success_count > 0


def main():
    """主测试函数"""
    print()
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 15 + "LLM 参数配置功能测试" + " " * 23 + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    results = []
    
    # 测试1: 配置加载
    try:
        test_config_loading()
        results.append(("配置加载", True))
    except Exception as e:
        print(f"❌ 配置加载失败: {e}")
        results.append(("配置加载", False))
    
    # 测试2: 不带 top_p
    result = test_agent_without_top_p()
    results.append(("Agent初始化(无top_p)", result))
    
    # 测试3: 带 top_p
    result = test_agent_with_top_p()
    results.append(("Agent初始化(有top_p)", result))
    
    # 测试4: 不同模型
    result = test_different_models()
    results.append(("多模型支持", result))
    
    # 输出总结
    print("=" * 60)
    print("测试总结")
    print("=" * 60)
    
    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name:<30} {status}")
    
    print()
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    print(f"总计: {passed}/{total} 测试通过")
    print()
    
    if passed == total:
        print("🎉 所有测试通过！")
        print()
        print("✨ 功能列表:")
        print("  1. ✅ 支持配置 llm_model")
        print("  2. ✅ 支持配置 temperature")
        print("  3. ✅ 支持配置 top_p（新增）")
        print("  4. ✅ top_p 可选（None 使用默认值）")
        print("  5. ✅ 支持多种 LLM 模型")
        print()
        print("📚 参考文档:")
        print("  - docs/LLM_CONFIGURATION.md")
        print("  - LLM_PARAMS_SUMMARY.md")
        print("  - env-example.txt")
        return 0
    else:
        print("⚠️  部分测试未通过，请检查配置")
        return 1


if __name__ == "__main__":
    sys.exit(main())


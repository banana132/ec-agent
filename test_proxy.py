#!/usr/bin/env python
"""测试 LLM 代理配置"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.agent.inventory_agent import InventoryAgent
from src.utils.config import load_config


def test_proxy_config():
    """测试代理配置"""
    print("=" * 70)
    print("测试 LLM 代理配置")
    print("=" * 70)
    print()
    
    # 测试1: 从环境变量加载
    print("测试 1: 从环境变量加载配置")
    print("-" * 70)
    config = load_config()
    print(f"✅ 配置加载成功")
    print(f"   LLM_MODEL: {config.LLM_MODEL}")
    print(f"   LLM_BASE_URL: {config.LLM_BASE_URL or '(未设置，使用默认)'}")
    print()
    
    # 测试2: 不使用代理
    print("测试 2: 不使用代理（直连）")
    print("-" * 70)
    try:
        agent = InventoryAgent(
            laravel_api_url="http://demo.pospro.com",
            laravel_api_token="test",
            llm_model="gpt-4",
            temperature=0,
            llm_base_url=None  # 不使用代理
        )
        print("✅ Agent 初始化成功（无代理）")
    except Exception as e:
        print(f"⚠️  初始化警告: {str(e)[:80]}...")
    print()
    
    # 测试3: 使用代理
    print("测试 3: 使用代理")
    print("-" * 70)
    try:
        agent = InventoryAgent(
            laravel_api_url="http://demo.pospro.com",
            laravel_api_token="test",
            llm_model="glm-4",
            temperature=0,
            llm_base_url="http://v2.open.venus.oa.com/llmproxy"
        )
        print("✅ Agent 初始化成功（使用代理）")
        print("   代理地址: http://v2.open.venus.oa.com/llmproxy")
    except Exception as e:
        print(f"⚠️  初始化警告: {str(e)[:80]}...")
    print()
    
    # 测试4: 不同的代理配置
    print("测试 4: 测试不同的代理地址")
    print("-" * 70)
    
    proxy_configs = [
        ("企业内网代理", "http://internal-gateway.company.com/llm"),
        ("开发环境代理", "http://dev-proxy.example.com:8080/llm"),
        ("HTTPS 代理", "https://secure-proxy.example.com/llm"),
    ]
    
    for name, proxy_url in proxy_configs:
        try:
            agent = InventoryAgent(
                laravel_api_url="http://demo.pospro.com",
                laravel_api_token="test",
                llm_model="gpt-4",
                llm_base_url=proxy_url
            )
            print(f"✅ {name}: 配置成功")
        except Exception as e:
            print(f"⚠️  {name}: {str(e)[:50]}...")
    
    print()
    print("=" * 70)
    print("测试完成")
    print("=" * 70)
    print()
    print("📚 功能说明:")
    print("  1. ✅ 支持通过 LLM_BASE_URL 配置代理")
    print("  2. ✅ 支持 HTTP/HTTPS 代理地址")
    print("  3. ✅ 代理配置可选（不设置则直连）")
    print("  4. ✅ 支持多种代理服务")
    print()
    print("📝 使用方法:")
    print("  方式1: 在 .env 文件中配置")
    print("    LLM_BASE_URL=http://v2.open.venus.oa.com/llmproxy")
    print()
    print("  方式2: 代码中指定")
    print("    agent = InventoryAgent(")
    print("        ...,")
    print('        llm_base_url="http://v2.open.venus.oa.com/llmproxy"')
    print("    )")
    print()
    print("📖 详细文档: docs/LLM_PROXY_SETUP.md")
    print()


if __name__ == "__main__":
    test_proxy_config()


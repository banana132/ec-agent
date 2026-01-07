"""配置管理模块"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv


# 加载环境变量
load_dotenv()


class Config(BaseSettings):
    """应用配置"""
    
    # POSPro API配置
    POSPRO_API_URL: str = os.getenv("POSPRO_API_URL", "http://localhost:8000")
    POSPRO_API_TOKEN: str = os.getenv("POSPRO_API_TOKEN", "")
    
    # LLM配置
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0"))
    
    # Agent配置
    MAX_ITERATIONS: int = int(os.getenv("MAX_ITERATIONS", "10"))
    ENABLE_VERBOSE: bool = os.getenv("ENABLE_VERBOSE", "true").lower() == "true"
    
    # 业务规则配置
    CRITICAL_DAYS_THRESHOLD: int = int(os.getenv("CRITICAL_DAYS_THRESHOLD", "3"))
    HIGH_PRIORITY_DAYS_THRESHOLD: int = int(os.getenv("HIGH_PRIORITY_DAYS_THRESHOLD", "7"))
    MEDIUM_PRIORITY_DAYS_THRESHOLD: int = int(os.getenv("MEDIUM_PRIORITY_DAYS_THRESHOLD", "14"))
    
    class Config:
        env_file = ".env"
        case_sensitive = True


def load_config() -> Config:
    """加载配置
    
    Returns:
        Config对象
    """
    return Config()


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
    
    # 数据源配置
    DATA_SOURCE: str = os.getenv("DATA_SOURCE", "api")  # api 或 database
    
    # 数据库配置（当DATA_SOURCE=database时使用）
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_DATABASE: str = os.getenv("DB_DATABASE", "pospro")
    DB_USER: str = os.getenv("DB_USER", "root")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    
    # LLM配置
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0"))
    LLM_TOP_P: Optional[float] = float(os.getenv("LLM_TOP_P")) if os.getenv("LLM_TOP_P") else None
    LLM_BASE_URL: Optional[str] = os.getenv("LLM_BASE_URL", None)
    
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


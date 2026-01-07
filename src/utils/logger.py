"""日志配置模块"""

import sys
from loguru import logger


def setup_logger(verbose: bool = False):
    """配置日志
    
    Args:
        verbose: 是否启用详细日志
    """
    # 移除默认处理器
    logger.remove()
    
    # 设置日志级别
    level = "DEBUG" if verbose else "INFO"
    
    # 添加控制台处理器
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=level,
        colorize=True
    )
    
    # 添加文件处理器
    logger.add(
        "logs/agent_{time:YYYY-MM-DD}.log",
        rotation="00:00",
        retention="30 days",
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
    )
    
    logger.info(f"日志系统初始化完成，级别: {level}")


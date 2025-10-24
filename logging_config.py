"""
Centralized logging configuration using Loguru for colored, beautiful logs.
"""
import sys
from typing import Optional
from loguru import logger

def setup_logging(level: str = "INFO", log_file: Optional[str] = None) -> None:
    """
    Set up Loguru logging configuration for the application.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional file path to write logs to
    """
    # Remove default handler
    logger.remove()
    
    # Add colored console handler
    logger.add(
        sys.stdout,
        level=level,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        colorize=True,
        backtrace=True,
        diagnose=True
    )
    
    # Add file handler if specified
    if log_file:
        logger.add(
            log_file,
            level=level,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            rotation="10 MB",
            retention="7 days",
            compression="zip"
        )
    
    # Configure third-party loggers to use Loguru
    import logging
    
    class InterceptHandler(logging.Handler):
        def emit(self, record):
            # Get corresponding Loguru level if it exists
            try:
                level = logger.level(record.levelname).name
            except ValueError:
                level = record.levelno
            
            # Find caller from where the logged message originated
            frame, depth = sys._getframe(6), 6
            while frame and frame.f_code.co_filename == logging.__file__:
                frame = frame.f_back
                depth += 1
            
            logger.opt(depth=depth, exception=record.exc_info).log(level, record.getMessage())
    
    # Intercept standard logging messages
    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)
    
    # Set specific loggers to appropriate levels
    logging.getLogger('httpx').setLevel(logging.WARNING)  # Reduce HTTP noise
    logging.getLogger('google_genai').setLevel(logging.WARNING)  # Reduce Google API noise
    
    logger.info(f"Loguru logging configured with level: {level}")
    if log_file:
        logger.info(f"Logs will also be written to: {log_file}")

def get_logger(name: str = None):
    """
    Get a logger instance. With Loguru, we can use the global logger or bind it to a name.
    
    Args:
        name: Optional logger name to bind to
        
    Returns:
        Logger instance
    """
    if name:
        return logger.bind(name=name)
    return logger

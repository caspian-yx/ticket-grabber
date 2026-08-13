"""ticket-grabber 公共方法库。

对外统一从这里导入，用法：
    from core import TicketBase, get_logger, load_settings
"""
from core.anti_bot import AntiBot, ClickGuard
from core.base import TicketBase
from core.browser import BrowserFactory
from core.config import load_settings
from core.exceptions import (
    ElementTimeoutError,
    RetryExhaustedError,
    SaleNotStartedError,
    TicketError,
)
from core.logger import get_logger
from core.scheduler import SaleScheduler

__all__ = [
    'TicketBase',
    'BrowserFactory',
    'SaleScheduler',
    'AntiBot',
    'ClickGuard',
    'TicketError',
    'ElementTimeoutError',
    'SaleNotStartedError',
    'RetryExhaustedError',
    'get_logger',
    'load_settings',
]

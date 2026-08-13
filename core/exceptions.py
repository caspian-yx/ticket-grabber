"""自定义异常体系。

根异常 TicketError，子类按失败原因细分，方便在 run() 里分别处理：
  - 等不到元素 → ElementTimeoutError
  - 开售条件没满足 → SaleNotStartedError
  - 重试耗尽 → RetryExhaustedError
"""


class TicketError(Exception):
    """抢票框架根异常。"""


class ElementTimeoutError(TicketError):
    """等待元素/条件超时。"""


class SaleNotStartedError(TicketError):
    """尚未开售，或开售条件未满足。"""


class RetryExhaustedError(TicketError):
    """重试次数耗尽仍失败。"""

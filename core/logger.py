"""日志模块：控制台 + 文件双输出。

用法：
    from core.logger import get_logger
    log = get_logger('demo')     # 同一名字复用同一 logger
    log.info('...'); log.warning('...')
"""
import logging
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler

from core.config import LOGS_DIR

_LOGGERS = {}


class _SafeConsole:
    """控制台安全输出包装。

    Windows 控制台常见 GBK 编码，遇到 emoji 等字符会抛 UnicodeEncodeError。
    包装后遇不可编码字符用 '?' 替换，保证日志/打印永不崩。
    """

    def __init__(self, stream):
        self._stream = stream

    def write(self, s):
        try:
            self._stream.write(s)
        except UnicodeEncodeError:
            enc = getattr(self._stream, 'encoding', None) or 'utf-8'
            self._stream.write(s.encode(enc, 'replace').decode(enc, 'replace'))

    def flush(self):
        try:
            self._stream.flush()
        except Exception:
            pass


# 启动即包装全局 stdout/stderr（不改变编码，只兜底替换不可编码字符）
sys.stdout = _SafeConsole(sys.stdout)
sys.stderr = _SafeConsole(sys.stderr)

# 控制台彩色级别（Windows 终端支持 ANSI 时生效，不支持也不报错）
_LEVEL_COLOR = {
    'DEBUG': '\033[90m',      # 灰
    'INFO': '\033[0m',        # 默认
    'WARNING': '\033[33m',    # 黄
    'ERROR': '\033[31m',      # 红
    'CRITICAL': '\033[35m',   # 紫
}
_RESET = '\033[0m'


def _make_console_handler():
    h = logging.StreamHandler()

    class ColorFormatter(logging.Formatter):
        def format(self, record):
            color = _LEVEL_COLOR.get(record.levelname, '')
            msg = super().format(record)
            return f'{color}{msg}{_RESET}'

    h.setFormatter(ColorFormatter('[%(asctime)s] [%(levelname)s] %(message)s', datefmt='%H:%M:%S'))
    return h


def _make_file_handler():
    LOGS_DIR.mkdir(exist_ok=True)
    fh = RotatingFileHandler(
        LOGS_DIR / f'ticket-{datetime.now():%Y%m%d}.log',
        encoding='utf-8',
        maxBytes=2 * 1024 * 1024,
        backupCount=3,
    )
    fh.setFormatter(logging.Formatter(
        '[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s', datefmt='%Y-%m-%d %H:%M:%S'))
    return fh


def get_logger(name='ticket'):
    """返回/创建指定名字的 logger（控制台彩色 + 当日日志文件）。"""
    if name in _LOGGERS:
        return _LOGGERS[name]
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    logger.addHandler(_make_console_handler())
    logger.addHandler(_make_file_handler())
    _LOGGERS[name] = logger
    return logger

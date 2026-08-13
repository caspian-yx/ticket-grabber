"""全局配置读取：settings.ini + 可选的 settings.local.ini 覆盖。

所有 core 模块都通过 load_settings() 拿同一份配置，
命令行 --config 传入别的 ini 会重置单例。
"""
from configparser import ConfigParser
from pathlib import Path

# 项目根目录 = 本文件的上两级（D:\ticket-grabber）
ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / 'assets'
PROFILES_DIR = ASSETS_DIR / 'profiles'
LOGS_DIR = ROOT / 'logs'

_config = None


class Settings:
    """对 settings.ini 的友好读取封装，缺省值兜底。"""

    def __init__(self, ini_path=None):
        self.parser = ConfigParser()
        self.ini_path = Path(ini_path) if ini_path else ROOT / 'settings.ini'
        if not self.ini_path.exists():
            raise FileNotFoundError(f'配置文件不存在: {self.ini_path}')
        self.parser.read(self.ini_path, encoding='utf-8')
        # 覆盖文件（可选的本地配置，不进版本库）
        local = ROOT / 'settings.local.ini'
        if local.exists():
            self.parser.read(local, encoding='utf-8')

    def _get(self, section, key, fallback=None):
        try:
            return self.parser.get(section, key)
        except Exception:
            return fallback

    # ---- browser ----
    @property
    def browser_path(self):
        return self._get('browser', 'browser_path', '') or None

    @property
    def headless(self):
        return self._get('browser', 'headless', 'false').strip().lower() == 'true'

    @property
    def user_agent(self):
        return self._get('browser', 'user_agent', '') or None

    # ---- behavior ----
    @property
    def min_delay(self):
        return float(self._get('behavior', 'min_delay', 0.3))

    @property
    def max_delay(self):
        return float(self._get('behavior', 'max_delay', 1.2))

    @property
    def click_interval(self):
        return float(self._get('behavior', 'click_interval', 0.06))

    @property
    def retry_times(self):
        return int(self._get('behavior', 'retry_times', 10))

    # ---- log ----
    @property
    def log_level(self):
        return self._get('log', 'level', 'INFO')


def load_settings(ini_path=None):
    """返回全局 Settings 单例。传 ini_path 会重新加载。"""
    global _config
    if _config is None or ini_path:
        _config = Settings(ini_path)
    return _config

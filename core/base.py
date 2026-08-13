"""TicketBase 基类：封装定位、点击、等待、重试等通用操作。

子类（如 sites/demo/bot.py）只需要：
    1. 继承 TicketBase
    2. 实现 run()，里面用 self.find / self.click / self.wait_visible 等编排业务步骤

底层细节（浏览器、日志、节流、人机模拟）全部在这里处理好了。
"""
import time

from core.anti_bot import AntiBot, ClickGuard
from core.browser import BrowserFactory
from core.config import load_settings
from core.exceptions import ElementTimeoutError, RetryExhaustedError
from core.logger import get_logger
from core.scheduler import SaleScheduler, is_displayed


class TicketBase:
    """抢票站点基类。"""

    def __init__(self, site_name, settings=None):
        self.settings = settings or load_settings()
        self.site_name = site_name
        self.log = get_logger(site_name)
        self.ab = AntiBot(self.settings)
        self.guard = ClickGuard(self.settings.click_interval)
        self.page = BrowserFactory(site_name, self.settings).create_page()
        self.scheduler = SaleScheduler(self.page, self.ab, self.guard)
        self.log.info('站点 %s：一切就绪', site_name)

    # ================= 定位 =================
    def find(self, selector, timeout=0):
        """定位单元素，找不到返回 None（不抛异常）。timeout=0 表示不等待立即返回。"""
        return self.page.ele(selector, timeout=timeout)

    def find_all(self, selector, timeout=0):
        """定位一组元素。"""
        return self.page.eles(selector, timeout=timeout)

    # ================= 等待 =================
    def wait_visible(self, selector, timeout=30, desc=None):
        """等元素可见，超时抛 ElementTimeoutError。"""
        desc = desc or f'等 {selector} 可见'
        ok = self.page.wait.ele_displayed(selector, timeout=timeout)
        if not ok:
            raise ElementTimeoutError(f'{desc} 超时（{timeout}s）')
        self.log.info('%s（OK）', desc)
        return True

    def wait_disappear(self, selector, timeout=30, desc=None):
        """等元素消失或隐藏（用于判断按钮状态切换/页面跳转）。"""
        desc = desc or f'等 {selector} 消失'
        self.scheduler.wait_until(
            lambda: self._gone(selector), timeout=timeout, desc=desc)

    def _gone(self, selector):
        """元素不存在或不可见 = 视为消失。"""
        ele = self.find(selector)
        return ele is None or not is_displayed(ele)

    # ================= 点击 =================
    def click(self, ele, human=True):
        """点击。human=True 走人机模拟（鼠标移动抖动），False 用原生 click。"""
        self.guard.pace()
        if human:
            self.ab.human_click(self.page, ele)
        else:
            ele.click()
        return self

    def click_until_gone(self, selector, timeout=30, max_clicks=300, desc='连点'):
        """连点直到元素消失 —— 抢票核心"立即购买"的封装。"""
        return self.scheduler.flash_click(
            lambda: self.find(selector), timeout=timeout,
            max_clicks=max_clicks, desc=desc)

    # ================= 取值 / 输入 / 滚动 =================
    def get_text(self, ele_or_selector):
        """取元素文本，自动清理多余空白（normalize-space）。"""
        ele = self.find(ele_or_selector) if isinstance(ele_or_selector, str) else ele_or_selector
        return ' '.join(ele.text.split()) if ele else ''

    def type_text(self, ele, text):
        """人类化输入（逐字符停顿）。"""
        self.ab.human_type(ele, text)

    def scroll_to(self, ele):
        """滚动到元素可见。"""
        ele.scroll.to_see()

    # ================= 重试 =================
    def retry(self, fn, times=None, interval=None, desc='操作'):
        """通用重试：fn 抛异常就等一会重试，直到次数耗尽。"""
        times = times or self.settings.retry_times
        interval = interval or self.settings.click_interval
        last_err = None
        for i in range(1, times + 1):
            try:
                result = fn()
                return result
            except Exception as e:
                last_err = e
                self.log.warning('%s 第 %d/%d 次失败：%s', desc, i, times, e)
                time.sleep(interval)
        raise RetryExhaustedError(f'{desc} 重试 {times} 次仍失败：{last_err}')

    # ================= 站点流程 =================
    def run(self):
        """子类实现：编排本站点的抢票步骤。"""
        raise NotImplementedError('子类必须实现 run()')

    def close(self):
        """关闭浏览器（结束时调用，释放资源）。"""
        try:
            self.page.quit()
            self.log.info('浏览器已关闭')
        except Exception:
            pass

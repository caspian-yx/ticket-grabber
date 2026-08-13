"""抢票调度：倒计时轮询、开售瞬间连点。

这是抢票"时机控制"的核心：
- wait_until：精确轮询等一个条件成立（比如"购买按钮可点"）
- flash_click：开售瞬间的连点逻辑，反复点击直到按钮消失（进入下一步）
"""
import time

from core.exceptions import ElementTimeoutError
from core.logger import get_logger

log = get_logger('scheduler')


def is_displayed(ele):
    """判断元素当前是否"可见可点"。

    注意：不能只用 states.is_displayed —— 它只查元素自身的 display 样式，
    元素藏在 display:none 的父容器里时它仍返回 True，会误判。
    改用 states.has_rect（元素是否有位置和尺寸）：父容器隐藏、元素被移除、
    或未渲染时它都返回 False，这正是"按钮还点不点得到"的判断。
    """
    try:
        return bool(ele.states.has_rect)
    except Exception:
        return False


class SaleScheduler:
    """抢票时机调度器。"""

    def __init__(self, page, anti_bot=None, guard=None):
        self.page = page
        self.ab = anti_bot
        self.guard = guard

    def wait_until(self, cond, timeout=300, interval=0.05, desc='等待条件成立'):
        """精确轮询直到 cond() 返回真值，或超时。

        参数:
            cond:     返回真/假的 callable
            timeout:  最长等待秒数
            interval: 轮询间隔秒数（开售前不需要太快）
            desc:     日志描述
        """
        start = time.perf_counter()
        last_log = 0.0
        while True:
            if cond():
                log.info('%s（已等待 %.2fs）', desc, time.perf_counter() - start)
                return True
            if time.perf_counter() - start > timeout:
                raise ElementTimeoutError(f'{desc} 超时（{timeout}s）')
            if time.perf_counter() - last_log > 5:  # 每 5 秒报一次进度
                log.info('%s：已等待 %.1fs...', desc, time.perf_counter() - start)
                last_log = time.perf_counter()
            time.sleep(interval)

    def flash_click(self, get_ele, timeout=30, max_clicks=300, desc='连点'):
        """开售瞬间连点：反复找按钮→点击→直到按钮消失（进入下一步）。

        参数:
            get_ele:   返回元素或 None 的 callable（通常 = lambda: self.find(selector)）
            timeout:   连点阶段总超时
            max_clicks: 连点次数上限（防止按钮一直不消失时死循环）
        """
        start = time.perf_counter()
        clicks = 0
        while time.perf_counter() - start < timeout:
            ele = get_ele()
            # 元素不存在、或被 JS 隐藏（display:none）都算"消失 = 进入下一步"
            if ele is None or not is_displayed(ele):
                log.info('%s结束：按钮已消失（共点击 %d 次）', desc, clicks)
                return True
            if self.guard:
                self.guard.pace()
            try:
                self.ab.human_click(self.page, ele)
                clicks += 1
            except Exception as e:
                log.warning('%s：点击异常，继续重试：%s', desc, e)
            if clicks >= max_clicks:
                log.warning('%s达到点击上限 %d 次，停止', desc, max_clicks)
                return False
        raise ElementTimeoutError(f'{desc}超时（{timeout}s，已点击 {clicks} 次）')

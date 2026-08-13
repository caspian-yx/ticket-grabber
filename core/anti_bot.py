"""反风控模块：只做"人机行为模拟"，不做自动过验证码。

边界约定（个人使用）：
- 随机延时、鼠标移动抖动、打字节奏 —— 让行为像真人，降低被机器识别的概率
- 验证码/滑块出现 → 暂停并提示人工处理，绝不去自动破解
"""
import random
import time

from core.config import load_settings
from core.exceptions import TicketError
from core.logger import get_logger

log = get_logger('anti_bot')


class AntiBot:
    """人机行为模拟器。"""

    def __init__(self, settings=None):
        self.settings = settings or load_settings()

    # ---------- 随机延时 ----------
    def human_delay(self):
        """两次操作之间的随机停顿，模拟真人节奏。"""
        t = random.uniform(self.settings.min_delay, self.settings.max_delay)
        time.sleep(t)
        return t

    # ---------- 人类化点击 ----------
    def human_click(self, page, ele):
        """人类化点击：鼠标先自然移动到按钮中心附近（轨迹+抖动），稍作停顿，再精确点击。

        注意：Actions.move_to 的 offset 相对元素**左上角**，直接给 (0,0) 会点在圆角外漏掉。
        所以先取元素中心坐标 + 随机抖动做视觉轨迹；真正触发点击用 ele.click()，
        它准确命中元素中心，不依赖鼠标当前位置。
        任何一步失败都退化为 ele.click()，不让一次异常打断抢票。
        """
        try:
            x, y = ele.rect.location
            w, h = ele.rect.size
            cx, cy = int(x + w / 2), int(y + h / 2)
            jx, jy = random.randint(-6, 6), random.randint(-6, 6)
            page.actions \
                .move_to((cx + jx, cy + jy),
                         duration=random.uniform(0.2, 0.5)) \
                .wait(random.uniform(0.05, 0.15))
        except Exception as e:
            log.warning('鼠标轨迹模拟失败（不影响点击）：%s', e)
        # 真正触发点击：先正常点，失败则用 JS 兜底（by_js 对部分特殊按钮有效）
        try:
            ele.click()
        except Exception:
            try:
                ele.click(by_js=True)
            except Exception as e:
                log.warning('点击失败（含 JS 兜底）：%s', e)
                raise

    # ---------- 人类化输入 ----------
    def human_type(self, ele, text):
        """逐字符输入，每次停顿一点点，模拟打字速度。"""
        ele.clear()
        for ch in text:
            ele.input(ch)
            time.sleep(random.uniform(0.05, 0.15))

    # ---------- 验证码人工处理 ----------
    def captcha_watch(self, page, selector, max_wait=600):
        """检测到验证码/滑块元素出现时暂停，等本人手动处理完再继续。

        判断"是否还在"用可见性（has_rect）而不是元素是否存在：
        真实站点的验证码处理完往往是隐藏/关闭，元素还在 DOM 里。
        参数:
            selector: 验证码容器元素的选择器
            max_wait: 最长等待人工处理的时间（秒），超时抛异常
        """
        if not self._captcha_present(page, selector):
            return
        log.warning('!! 检测到验证码/滑块（%s），请手动处理！处理完成后程序自动继续。', selector)
        waited = 0
        while self._captcha_present(page, selector):
            if waited >= max_wait:
                raise TicketError(f'验证码人工处理超时（{max_wait}s）')
            time.sleep(1)
            waited += 1
        log.info('验证码已处理完毕，继续抢票')

    @staticmethod
    def _captcha_present(page, selector):
        """验证码容器当前是否可见（隐藏或移除都算处理完）。"""
        ele = page.ele(selector, timeout=0)
        if ele is None:
            return False
        try:
            return bool(ele.states.has_rect)
        except Exception:
            return True


class ClickGuard:
    """点击节流器：限制两次点击的最小间隔，防止"机器节奏"连点被识别。

    抢票核心是快速连点，但不能快到不像人——用最小间隔把速度压在一个
    接近真人手速的范围（settings 里 click_interval 可调）。
    """

    def __init__(self, min_interval=0.06):
        self.min_interval = min_interval
        self._last = 0.0

    def pace(self):
        """如果距离上次点击太近，就睡到满足最小间隔。"""
        now = time.perf_counter()
        gap = self.min_interval - (now - self._last)
        if gap > 0:
            time.sleep(gap)
        self._last = time.perf_counter()

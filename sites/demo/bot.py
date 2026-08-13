"""demo 抢票流程 —— 第一个 model，作为以后真实站点子项目的模板。

流程：打开页面 → 等倒计时归零（购买按钮解锁）→ 开售瞬间连点 → 选票档数量 → 提交 → 成功

所有底层操作（定位/点击/等待/人机模拟/日志）都来自 core 公共方法，
这个文件里只有"业务步骤"，以后照抄这个结构写真实站点即可。
"""
from core.base import TicketBase
from core.config import load_settings
from sites.demo import config, selectors


class DemoBot(TicketBase):
    """本地模拟抢票流程。"""

    def __init__(self, site_name='demo', settings=None, **kwargs):
        super().__init__(site_name=site_name, settings=settings or load_settings(), **kwargs)

    def run(self):
        self.log.info('=' * 50)
        self.log.info('开始抢票（模拟）：%s', config.BASE_URL)
        self.log.info('=' * 50)

        # 1. 打开页面，等加载完成
        self.page.get(config.BASE_URL)
        self.wait_visible(selectors.WAITING_HINT, timeout=10, desc='等待页面加载')

        # 2. 等"距离开售"倒计时归零 → 购买按钮解锁
        self.log.info('等待开售（倒计时 %s 秒）...', config.SALE_SECONDS)
        self.scheduler.wait_until(
            self._buy_btn_ready,
            timeout=config.SALE_SECONDS + 30,
            desc='等待购买按钮解锁',
        )

        # 3. 开售瞬间连点"立即购买"，直到按钮消失（进入下单页）
        self.click_until_gone(selectors.BUY_BTN, timeout=30, max_clicks=300, desc='连点立即购买')

        # 4. 选票档 + 填数量
        self.wait_visible(selectors.ORDER_FORM, timeout=10, desc='等待下单表单出现')
        self._select_tier()
        self._set_quantity(1)

        # 5. 提交订单 →（可选验证码人工处理）→ 等成功提示
        self.click(self.find(selectors.SUBMIT_BTN), human=False)
        if config.WITH_CAPTCHA:
            self.ab.captcha_watch(self.page, selectors.CAPTCHA_BOX)
        self.wait_visible(selectors.SUCCESS_TOAST, timeout=15, desc='等待成功提示')

        self.log.info('[成功] 抢票成功！订单已提交，请在 15 分钟内完成支付。')
        return True

    # ---------------- 子步骤 ----------------
    def _buy_btn_ready(self):
        """购买按钮是否已解锁（disabled 属性被移除 = 开售了）。"""
        btn = self.find(selectors.BUY_BTN)
        return bool(btn) and btn.attr('disabled') is None

    def _select_tier(self):
        """选票档：用 SelectElement 按下拉索引选第 2 档。"""
        tier = self.find(selectors.TIER_SELECT)
        if tier:
            tier.select.by_index(1)
            # 打印实际选中的那一项（不是整个下拉的全文）
            selected = tier.select.selected_option
            self.log.info('已选票档：%s', selected.text if selected else '(未知)')
        else:
            self.log.warning('票档下拉未找到，跳过')

    def _set_quantity(self, n):
        """填数量：人类化输入（演示 type_text）。"""
        qty = self.find(selectors.QUANTITY_INPUT)
        if qty:
            self.type_text(qty, str(n))
            self.log.info('数量已设为 %s', n)
        else:
            self.log.warning('数量输入框未找到，跳过')

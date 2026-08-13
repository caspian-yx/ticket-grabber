"""浏览器工厂：根据全局配置创建 ChromiumPage。

关键设计：
- 每个站点一个独立 profile（assets/profiles/<site>_profile），登录态互不干扰
- 复用系统 Chrome，保持真实浏览器指纹
- 关闭自动化检测开关、随机端口，降低被识别风险
"""
from DrissionPage import ChromiumOptions, ChromiumPage

from core.config import PROFILES_DIR, load_settings
from core.logger import get_logger

log = get_logger('browser')


class BrowserFactory:
    """按站点名创建浏览器页面。"""

    def __init__(self, site_name, settings=None):
        self.site_name = site_name
        self.settings = settings or load_settings()

    def _build_options(self):
        co = ChromiumOptions()

        # 1. 登录态按站点隔离
        profile_dir = PROFILES_DIR / f'{self.site_name}_profile'
        profile_dir.mkdir(parents=True, exist_ok=True)
        kwargs = {'user_data_path': str(profile_dir)}
        if self.settings.browser_path:
            kwargs['browser_path'] = self.settings.browser_path
        co.set_paths(**kwargs)

        # 2. 反自动化检测
        co.set_argument('--disable-blink-features=AutomationControlled')
        co.set_argument('--disable-infobars')

        # 3. UA 覆盖（可选）
        if self.settings.user_agent:
            co.set_user_agent(self.settings.user_agent)

        # 4. 无头模式（抢票建议 false）
        co.headless(self.settings.headless)

        # 5. 随机端口，避免与已开的 Chrome 实例冲突
        co.auto_port()

        return co

    def create_page(self) -> ChromiumPage:
        """创建并返回一个 ChromiumPage（首次会用新 profile，之后复用登录态）。"""
        co = self._build_options()
        page = ChromiumPage(co)
        log.info('浏览器已启动：%s（profile: %s）', self.site_name,
                 PROFILES_DIR / f'{self.site_name}_profile')
        return page

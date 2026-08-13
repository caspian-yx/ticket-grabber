"""demo 站点配置。

这是本地模拟抢票页，路径用 file:// 打开，不联网、零风险。
以后做真实站点：把 BASE_URL 换成真实抢票页地址，SALE_SECONDS 换成实际开售倒计时。
"""
from pathlib import Path

# 本地模拟页：文件协议打开（D:\ticket-grabber\demo_page\index.html）
DEMO_PAGE = Path(__file__).resolve().parents[2] / 'demo_page' / 'index.html'
BASE_URL = DEMO_PAGE.as_uri()

# 模拟参数
SALE_SECONDS = 20        # 页面倒计时秒数（也可在 URL 加 ?sec=5 覆盖）
WITH_CAPTCHA = False     # 设为 True 则模拟"提交后弹验证码"，用来演示人工处理钩子

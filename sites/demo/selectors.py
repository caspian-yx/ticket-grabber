"""demo 站点页面元素选择器。

集中管理所有选择器 —— 页面结构变了只改这里，不动 bot.py 业务逻辑。
以后做真实站点时，把每个元素的选择器（XPath 或 CSS）填在这里，
先在浏览器 F12 Console 用 $x() / querySelectorAll() 验证唯一性再抄过来。
"""
# ---- 开售阶段 ----
WAITING_HINT = '#waiting-hint'        # 加载提示
COUNTDOWN = '#countdown'              # 倒计时数字
BUY_BTN = '#buy-btn'                  # 立即购买按钮（倒计时归零后解锁）

# ---- 下单表单 ----
ORDER_FORM = '#stage-form'            # 下单表单容器
TIER_SELECT = '#tier'                 # 票档下拉
QUANTITY_INPUT = '#quantity'          # 数量输入框
SUBMIT_BTN = '#submit-btn'            # 提交订单按钮

# ---- 验证码（可选模拟）----
CAPTCHA_BOX = '#captcha-box'          # 验证码容器（出现即触发人工处理）

# ---- 成功 ----
SUCCESS_TOAST = '#success-toast'      # 抢票成功提示

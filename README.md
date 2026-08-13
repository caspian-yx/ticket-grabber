# ticket-grabber · 抢票框架

基于 **DrissionPage** 的模块化抢票框架。公共方法全部在 `core/`，每个目标站点一个子文件夹，以后要抢哪个网站，加一个子文件夹、调用内置方法即可。

> ⚠️ **个人学习使用**。只做行为层面的人机模拟，不破解验证码、不批量并发、不做黄牛。
> 请遵守各票务平台的服务条款，风险自担。

---

## 快速开始

```bash
cd D:\ticket-grabber

# 0. 安装依赖（只用 DrissionPage，版本和公司项目一致）
pip install -r requirements.txt

# 1. 环境体检
python run.py --doctor

# 2. 跑第一个 demo（本地模拟抢票，不联网）
python run.py --site demo
```

demo 会打开本地模拟页：**倒计时 20 秒 → 归零按钮解锁 → 开售瞬间连点 → 选票档 → 填数量 → 提交 → 抢票成功**。
想快速看效果，把 `sites/demo/config.py` 里 `SALE_SECONDS` 改小，或打开页面时加 `?sec=5`。

---

## 目录结构

```
ticket-grabber/
├── run.py                  # 命令行入口（--site / --doctor / --config）
├── settings.ini            # 全局配置（浏览器、延时、重试）
├── core/                   # ★ 公共方法库（不要动，直接调用）
│   ├── browser.py          #   BrowserFactory：创建浏览器、登录态隔离、反自动化参数
│   ├── base.py             #   TicketBase：定位/点击/等待/重试/滚动 全封装
│   ├── scheduler.py        #   SaleScheduler：倒计时轮询、开售瞬间连点
│   ├── anti_bot.py         #   AntiBot：随机延时、鼠标抖动、打字节奏、验证码人工处理
│   ├── logger.py           #   控制台 + 日志文件双输出
│   ├── config.py           #   读 settings.ini
│   └── exceptions.py       #   异常体系
├── sites/                  # ★ 每个目标站点一个子文件夹
│   ├── __init__.py         #   站点注册表（新增站点在这里登记）
│   └── demo/               #   第一个 model：本地模拟抢票（照抄它写真实站点）
│       ├── config.py       #     站点 URL、倒计时等配置
│       ├── selectors.py    #     页面元素选择器（集中管理）
│       └── bot.py          #     抢票业务流程
├── demo_page/index.html    # 本地模拟抢票页
├── assets/profiles/        # 浏览器登录态（按站点隔离，自动生成）
└── logs/                   # 运行日志（自动生成）
```

---

## 核心公共方法（core/）

| 方法 | 作用 |
|------|------|
| `TicketBase.find(selector)` | 定位元素，找不到返回 None 不抛异常 |
| `TicketBase.wait_visible(selector, timeout)` | 等元素可见，超时报错 |
| `TicketBase.wait_disappear(selector)` | 等元素消失 |
| `TicketBase.click(ele, human=True)` | 点击，默认走人机模拟（鼠标移动抖动） |
| `TicketBase.click_until_gone(selector)` | **连点直到元素消失** —— 抢"立即购买"的核心 |
| `TicketBase.type_text(ele, text)` | 人类化输入（逐字符停顿） |
| `TicketBase.get_text(ele)` | 取文本并清理空白（normalize-space） |
| `TicketBase.retry(fn, times)` | 通用重试，失败自动重来 |
| `SaleScheduler.wait_until(cond, timeout)` | 精确轮询等一个条件（如"按钮解锁"） |
| `AntiBot.human_delay()` | 两次操作间随机停顿 |
| `AntiBot.captcha_watch(selector)` | 检测到验证码 → 暂停提示人工处理，完成自动继续 |
| `get_logger(name)` | 控制台 + 文件日志 |

---

## 新站点接入 5 步（照抄 sites/demo）

1. **复制文件夹**：把 `sites/demo` 复制为 `sites/<新站点>/`，三个文件都改
2. **改 `config.py`**：`BASE_URL` 换成真实抢票页地址
3. **改 `selectors.py`**：打开网页 F12 → Console 用 `$x('...')` / `querySelectorAll()` 验证选择器**全局唯一**（沿用学校爬虫的"唯一容器定位"心法）→ 填进来
4. **改 `bot.py` 的 `run()`**：编排你的抢票步骤，全部调用 core 公共方法
5. **登记**：在 `sites/__init__.py` 的 `SITES` 里加一行，然后 `python run.py --site <新站点>`

真实站点和 demo 的差异主要在 **选择器和页面结构**；核心节奏（等开售→连点→选档→提交→成功）是一样的。

---

## 配置（settings.ini）

```ini
[browser]
browser_path =        ; 留空 = 用系统 Chrome
headless = false      ; 抢票务必 false（无头易被识别，也看不到过程）

[behavior]
min_delay = 0.3       ; 人机延时范围
max_delay = 1.2
click_interval = 0.06 ; 连点最小间隔（太小易被风控）
retry_times = 10
```

---

## 反风控边界（个人用途约定）

**只做**：人机行为模拟（随机延时、鼠标轨迹抖动、打字节奏）、登录态复用、关闭自动化检测标识。

**不做**：
- ❌ 自动破解滑块/验证码 —— 出现时程序暂停，本人手动处理
- ❌ 批量多账号并发抢票
- ❌ 逆向接口签名直接下单

---

## 常见问题

**Q：首次运行会打开新浏览器窗口，要我扫码登录？**
A：对。登录一次后登录态保存在 `assets/profiles/<站点>_profile`，下次自动复用，不用再登录。

**Q：demo 的倒计时太慢，怎么调快？**
A：改 `sites/demo/config.py` 的 `SALE_SECONDS`，或浏览器地址栏打开页面时加 `?sec=5`。

**Q：日志在哪看？**
A：控制台实时输出 + `logs/ticket-YYYYMMDD.log`。

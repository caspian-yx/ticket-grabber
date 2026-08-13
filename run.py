"""ticket-grabber 命令行入口。

用法：
    python run.py --doctor              # 环境体检（先跑这个确认没问题）
    python run.py --site demo           # 跑指定站点抢票流程
    python run.py --site demo --config my.ini   # 用自定义配置覆盖

    demo 页面倒计时可在 URL 里缩短：打开 demo_page/index.html?sec=5
"""
import argparse
import sys


def doctor():
    """环境体检：依赖、浏览器、站点注册表。"""
    print('=' * 52)
    print('  ticket-grabber 环境体检')
    print('=' * 52)
    ok = True

    # 1. DrissionPage
    try:
        import DrissionPage
        print(f'[OK]   DrissionPage 版本：{DrissionPage.__version__}')
    except Exception as e:
        print(f'[FAIL] DrissionPage 导入失败：{e}')
        ok = False

    # 2. 浏览器（构建 ChromiumOptions，不真正开窗口）
    try:
        from DrissionPage import ChromiumOptions
        co = ChromiumOptions()
        path = co.browser_path or '系统默认 Chrome/Edge'
        print(f'[OK]   浏览器可执行文件：{path}')
    except Exception as e:
        print(f'[FAIL] 浏览器检测失败：{e}')
        ok = False

    # 3. 核心模块导入
    try:
        from core import TicketBase, BrowserFactory, SaleScheduler, AntiBot
        print('[OK]   核心公共方法库可导入（base/browser/scheduler/anti_bot）')
    except Exception as e:
        print(f'[FAIL] 核心模块导入失败：{e}')
        ok = False

    # 4. 配置读取
    try:
        from core.config import load_settings
        s = load_settings()
        print(f'[OK]   配置读取：headless={s.headless}，延时={s.min_delay}~{s.max_delay}s，连点间隔={s.click_interval}s')
    except Exception as e:
        print(f'[FAIL] 配置读取失败：{e}')
        ok = False

    # 5. 站点注册表
    try:
        from sites import SITES
        print(f'[OK]   已注册站点：{"、".join(SITES)}')
    except Exception as e:
        print(f'[FAIL] 站点注册表读取失败：{e}')
        ok = False

    print('=' * 52)
    print('[结果] ' + ('体检通过' if ok else '体检未通过，请按上方 FAIL 项排查'))
    return ok


def main():
    parser = argparse.ArgumentParser(description='ticket-grabber 抢票框架')
    parser.add_argument('--site', default=None, help='站点名（见 sites/__init__.py 注册表）')
    parser.add_argument('--doctor', action='store_true', help='环境体检（不启动浏览器）')
    parser.add_argument('--config', default=None, help='覆盖配置文件（ini）路径')
    args = parser.parse_args()

    if args.doctor:
        sys.exit(0 if doctor() else 1)

    if not args.site:
        print('请指定站点：python run.py --site <名称>')
        print('可用站点：', end='')
        from sites import SITES
        print('、'.join(SITES))
        print('或先跑环境体检：python run.py --doctor')
        sys.exit(2)

    # 配置覆盖（须在创建机器人前加载）
    from core.config import load_settings
    if args.config:
        load_settings(args.config)

    from sites import get_bot
    bot = get_bot(args.site)
    try:
        bot.run()
    except KeyboardInterrupt:
        print('\n已手动中断，退出。')
    except Exception as e:
        print(f'\n抢票失败：{e}')
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        bot.close()


if __name__ == '__main__':
    main()

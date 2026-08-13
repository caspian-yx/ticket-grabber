"""站点注册表：新站点在这里登记，run.py --site 才能找到。

登记格式：'站点名': ('sites.<包名>.bot', '机器人类名')

新增一个站点子项目（照抄 sites/demo）：
    1. 复制 sites/demo 为 sites/<新站点名>/
    2. 改 config.py（真实 URL、倒计时）、selectors.py（真实选择器，先 F12 验证唯一性）
    3. 在 bot.py 里重写 run() 的业务步骤
    4. 在下面 SITES 里加一行
"""
SITES = {
    'demo': ('sites.demo.bot', 'DemoBot'),
}


def get_bot(site_name, **kwargs):
    """按名字创建站点机器人实例。"""
    if site_name not in SITES:
        raise KeyError(f'未知站点：{site_name}，可用：{list(SITES)}')
    mod_path, cls_name = SITES[site_name]
    mod = __import__(mod_path, fromlist=[cls_name])
    cls = getattr(mod, cls_name)
    return cls(site_name=site_name, **kwargs)

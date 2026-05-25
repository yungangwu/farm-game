"""等级/经济系统常量和工具函数"""

# 土地解锁配置: (解锁等级, 新增土地数, 费用)
LAND_UNLOCK_TABLE = [
    (1, 6, 0),         # 初始6块
    (5, 2, 500),
    (10, 2, 2000),
    (15, 2, 5000),
    (20, 2, 10000),
    (25, 2, 20000),
    (30, 2, 50000),
    (35, 2, 100000),
    (40, 2, 200000),
    (45, 2, 500000),
    (50, 2, 1000000),
]

# 土地等级配置: (等级, 产量加成, 升级费用)
LAND_LEVEL_TABLE = {
    1: (1.00, 0),
    2: (1.10, 200),
    3: (1.25, 1000),
    4: (1.45, 5000),
    5: (1.70, 20000),
}


def get_max_plots_by_level(level: int) -> int:
    """根据等级计算最大土地数"""
    total = 0
    for req_level, count, _ in LAND_UNLOCK_TABLE:
        if level >= req_level:
            total += count
    return total


def get_next_land_unlock(level: int) -> dict | None:
    """获取下一次土地解锁信息"""
    for req_level, count, cost in LAND_UNLOCK_TABLE:
        if level < req_level:
            return {"level": req_level, "plots": count, "cost": cost}
    return None


def get_land_upgrade_cost(current_level: int) -> dict | None:
    """获取土地升级费用"""
    if current_level >= 5:
        return None  # 已满级
    next_level = current_level + 1
    if next_level in LAND_LEVEL_TABLE:
        multiplier, cost = LAND_LEVEL_TABLE[next_level]
        return {"level": next_level, "multiplier": multiplier, "cost": cost}
    return None


def get_exp_for_level(level: int) -> int:
    """升级到指定等级所需经验: N × 100 × (1 + N/10)"""
    return int(level * 100 * (1 + level / 10))


def calculate_level(total_exp: int) -> tuple[int, int, int]:
    """
    根据总经验计算当前等级、当前等级已获经验、升下一级还需经验
    返回: (level, current_exp, exp_to_next)
    """
    level = 1
    exp_remaining = total_exp
    while True:
        needed = get_exp_for_level(level)
        if exp_remaining >= needed:
            exp_remaining -= needed
            level += 1
        else:
            break
    return level, exp_remaining, get_exp_for_level(level)


# 每日签到奖励
DAILY_SIGNIN_REWARDS = {
    1: {"coins": 50, "exp": 20, "desc": "第1天: 50金币+20经验"},
    2: {"coins": 80, "exp": 30, "desc": "第2天: 80金币+30经验"},
    3: {"coins": 100, "exp": 40, "desc": "第3天: 100金币+40经验"},
    4: {"coins": 120, "exp": 50, "desc": "第4天: 120金币+50经验"},
    5: {"coins": 200, "exp": 80, "diamonds": 5, "desc": "第5天: 200金币+80经验+5钻石"},
    6: {"coins": 150, "exp": 60, "desc": "第6天: 150金币+60经验"},
    7: {"coins": 300, "exp": 100, "diamonds": 10, "desc": "第7天: 300金币+100经验+10钻石(大奖)"},
}

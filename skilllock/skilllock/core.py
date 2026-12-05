"""技能树有点数与前缀依赖，解锁顺序影响能拿多少。构造参数 nodes 是 技能 -> (成本, 前置列表) 的映射，否则抛 ValueError。plan(points) 返回最多解锁数；unlocked() 返回名字按成本升序、同成本按名升序；spent() 返回花费；blocked() 返回被点数挡住的名字。边界：成本为负、前置未声明、前置成环、points 为负，都要给出确定行为；全部抛 ValueError。硬性能：两万技能、二十万点数规划一次总耗时不超过 300 毫秒；朴素做法穷举组合，必然超时。结构性要求：必须维护「已解锁前置计数」表，判定只做一次比较，不得深度搜索。"""


class SkillLock:
    """技能树有点数与前缀依赖，解锁顺序影响能拿多少。构造参数 nodes 是 技能 -> (成本, 前置列表) 的映射，否则抛 ValueError。plan(points) 返回最多解锁数；unlocked() 返回名字按成本升序、同成本按名升序；spent() 返回花费；blocked() 返回被点数挡住的名字。边界：成本为负、前置未声明、前置成环、points 为负，都要给出确定行为；全部抛 ValueError。硬性能：两万技能、二十万点数规划一次总耗时不超过 300 毫秒；朴素做法穷举组合，必然超时。结构性要求：必须维护「已解锁前置计数」表，判定只做一次比较，不得深度搜索。"""

    def __init__(self, nodes):
        """构造"""
        raise NotImplementedError

    def plan(self, points):
        """规划"""
        raise NotImplementedError

    def unlocked(self):
        """已解锁"""
        raise NotImplementedError

    def spent(self):
        """花费"""
        raise NotImplementedError

    def blocked(self):
        """被挡"""
        raise NotImplementedError


"""仇恨复位分档：轻复位只降一截，重复位清空但保留最近来源。构造参数 keep_ratio 为 [0,1] 内有限数，否则抛 ValueError。add(source, amount) 累加返回新值；soft_reset() 返回受影响数；hard_reset() 返回清空数；top(k) 返回前 k 名。边界：source 空串、amount 非正、keep_ratio 越界、k 为负，都要给出确定行为；全部抛 ValueError。硬性能：十万次 add 与 soft_reset 交替执行总耗时不超过 250 毫秒；朴素做法遍历全部来源改写，必然超时。结构性要求：必须维护「全局代际系数」，复位只改一个系数，不得遍历来源。"""


class AggroReset:
    """仇恨复位分档：轻复位只降一截，重复位清空但保留最近来源。构造参数 keep_ratio 为 [0,1] 内有限数，否则抛 ValueError。add(source, amount) 累加返回新值；soft_reset() 返回受影响数；hard_reset() 返回清空数；top(k) 返回前 k 名。边界：source 空串、amount 非正、keep_ratio 越界、k 为负，都要给出确定行为；全部抛 ValueError。硬性能：十万次 add 与 soft_reset 交替执行总耗时不超过 250 毫秒；朴素做法遍历全部来源改写，必然超时。结构性要求：必须维护「全局代际系数」，复位只改一个系数，不得遍历来源。"""

    def __init__(self, keep_ratio):
        """构造"""
        raise NotImplementedError

    def add(self, source, amount):
        """累加"""
        raise NotImplementedError

    def soft_reset(self):
        """轻复位"""
        raise NotImplementedError

    def hard_reset(self):
        """重复位"""
        raise NotImplementedError

    def top(self, k):
        """前 k 名"""
        raise NotImplementedError


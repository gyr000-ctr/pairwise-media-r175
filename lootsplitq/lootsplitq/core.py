"""掉落有最小堆叠单位：分不出整堆的零头要留在地上，不能硬塞给某个人。构造参数 total 为非负整数，unit 为不小于 2 的整数，否则抛 ValueError。split(weights) 返回各人所得整数列表，每一项必须是 unit 的非负整数倍；remainder() 返回分不出去的零头；check() 返回所得加零头是否等于 total；quotas(weights) 返回理想份额（浮点）。边界：权重全零、权重为负、total 小于 unit、unit 为 0、空权重，都要给出确定行为；其中前四类抛 ValueError，空权重返回空列表。硬性能：二十万权重切分一次总耗时不超过 200 毫秒；朴素做法逐个取整再迭代修正，必然超时。结构性要求：必须维护「理想份额 + 余数排序索引」，一次分配完再按单位向下取整，不得迭代修正。领域约束：每份必须是 unit 的整数倍，且 remainder 必须严格小于 unit 加 总权重份额折算后的单位量，check 必须恒为 True。"""


class LootSplitQ:
    """掉落有最小堆叠单位：分不出整堆的零头要留在地上，不能硬塞给某个人。构造参数 total 为非负整数，unit 为不小于 2 的整数，否则抛 ValueError。split(weights) 返回各人所得整数列表，每一项必须是 unit 的非负整数倍；remainder() 返回分不出去的零头；check() 返回所得加零头是否等于 total；quotas(weights) 返回理想份额（浮点）。边界：权重全零、权重为负、total 小于 unit、unit 为 0、空权重，都要给出确定行为；其中前四类抛 ValueError，空权重返回空列表。硬性能：二十万权重切分一次总耗时不超过 200 毫秒；朴素做法逐个取整再迭代修正，必然超时。结构性要求：必须维护「理想份额 + 余数排序索引」，一次分配完再按单位向下取整，不得迭代修正。领域约束：每份必须是 unit 的整数倍，且 remainder 必须严格小于 unit 加 总权重份额折算后的单位量，check 必须恒为 True。"""

    def __init__(self, total, unit):
        """构造"""
        raise NotImplementedError

    def split(self, weights):
        """切分"""
        raise NotImplementedError

    def remainder(self):
        """零头"""
        raise NotImplementedError

    def check(self):
        """总和校验"""
        raise NotImplementedError

    def quotas(self, weights):
        """理想份额"""
        raise NotImplementedError

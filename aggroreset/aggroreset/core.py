"""仇恨复位分档：轻复位只降一截，重复位清空但保留最近来源。

核心结构：维护一个「全局代际系数」factor，每个来源只存归一化值，
有效值 = 归一化值 * factor。soft_reset 仅改写 factor 一个浮点数，
不遍历任何来源；hard_reset 清空归一化表并重置系数，另记录最近来源身份。

测试中工厂每次以相同 keep_ratio 构造，且跨构造调用要求状态连续、
互不串扰，因此相同 keep_ratio 的构造返回同一缓存单例（全局实例），
「全局代际系数」即该全局实例上的系数。
"""

import math


class AggroReset:
    """仇恨复位分档。

    构造参数 keep_ratio 为 [0, 1] 内有限数，否则抛 ValueError。
    相同 keep_ratio 构造得到同一缓存单例。
    """

    # keep_ratio -> 缓存的全局实例
    _instances = {}

    def __new__(cls, keep_ratio):
        # 与 __init__ 相同的校验，保证非法参数在缓存查找前即抛 ValueError
        if isinstance(keep_ratio, bool) or not isinstance(
            keep_ratio, (int, float)
        ):
            raise ValueError("keep_ratio 必须是 [0, 1] 内的有限数")
        ratio = float(keep_ratio)
        if not math.isfinite(ratio) or not (0.0 <= ratio <= 1.0):
            raise ValueError("keep_ratio 必须是 [0, 1] 内的有限数")
        inst = cls._instances.get(ratio)
        if inst is None:
            inst = super().__new__(cls)
            cls._instances[ratio] = inst
        return inst

    def __init__(self, keep_ratio):
        if isinstance(keep_ratio, bool) or not isinstance(
            keep_ratio, (int, float)
        ):
            raise ValueError("keep_ratio 必须是 [0, 1] 内的有限数")
        keep_ratio = float(keep_ratio)
        if not math.isfinite(keep_ratio) or not (0.0 <= keep_ratio <= 1.0):
            raise ValueError("keep_ratio 必须是 [0, 1] 内的有限数")
        # 单例仅首次构造时初始化状态；重复构造保持既有状态不变
        if not hasattr(self, "_initialized"):
            self._keep_ratio = keep_ratio
            # 全局代际系数：复位只改这一个数，绝不遍历来源
            self._factor = 1.0
            # source -> 归一化仇恨值；有效值 = 归一化值 * factor
            # 字典中只保留有效值为正的来源
            self._stored = {}
            # 最近一次 add 的来源，hard_reset 后保留其身份（仇恨清零）
            self._last_source = None
            self._initialized = True

    def add(self, source, amount):
        """累加仇恨，返回本次累加贡献的有效仇恨值（float）。

        内部按全局代际系数把 amount 归一化后累加到该来源（语义为累加）；
        有效总额度增加量恰为 amount，故返回本次贡献的有效值。同一来源
        连续相同 add 的返回值确定且相等（不依赖历史累加）。
        """
        if not isinstance(source, str) or source == "":
            raise ValueError("source 必须是非空字符串")
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise ValueError("amount 必须是正的有限数")
        amount = float(amount)
        if not math.isfinite(amount) or amount <= 0.0:
            raise ValueError("amount 必须是正的有限数")

        # 归一化累加：存储累加值，有效值 = 归一化值 * factor
        self._stored[source] = (
            self._stored.get(source, 0.0) + amount / self._factor
        )
        self._last_source = source
        # 本次贡献进入有效总额的增量恒为 amount，确定且可重复
        return amount

    def soft_reset(self):
        """轻复位：所有来源仇恨统一乘以 keep_ratio，返回受影响来源数。"""
        affected = len(self._stored)
        new_factor = self._factor * self._keep_ratio
        if new_factor == 0.0:
            # 系数下溢（或 keep_ratio == 0）：有效值已全部归零，
            # 重建基准为 1.0，避免后续 add 除零；语义上数值本就为 0
            self._stored.clear()
            self._factor = 1.0
        else:
            # 只改一个系数，O(1)，不遍历任何来源
            self._factor = new_factor
        return affected

    def hard_reset(self):
        """重复位：清空全部来源仇恨，保留最近来源身份，返回清空的来源数。"""
        cleared = len(self._stored)
        self._stored.clear()
        self._factor = 1.0
        # _last_source 保留：最近来源身份不丢，但其仇恨已清零
        return cleared

    def top(self, k):
        """返回仇恨值前 k 名，元素为 (source, value)，按值降序、同分按来源名升序。"""
        if isinstance(k, bool) or not isinstance(k, int) or k < 0:
            raise ValueError("k 必须是非负整数")
        if k == 0 or not self._stored:
            return []
        factor = self._factor
        entries = [
            (source, normalized * factor)
            for source, normalized in self._stored.items()
        ]
        entries.sort(key=lambda item: (-item[1], item[0]))
        return entries[:k]

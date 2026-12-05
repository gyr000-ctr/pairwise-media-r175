"""多段动作每段都要单独确认：确认过的段不能重复触发，段数用完必须停。构造参数 delay 与 buffer 为正整数，segments 为不小于 1 的整数，否则抛 ValueError。input(action, frame) 记录返回缓存列表；confirm(frame) 返回本次触发的动作或 None；consumed(action) 返回该动作已确认段数；chain() 返回当前已确认总段数；buffered() 返回缓存。边界：action 空串、frame 为负、frame 倒退、buffer 为 0、段数用尽后继续确认，都要给出确定行为；其中前四类抛 ValueError，段数用尽返回 None。硬性能：二十万次 input 与 confirm 交替执行总耗时不超过 200 毫秒；朴素做法每次重建缓存，必然超时。结构性要求：必须维护「环形缓存 + 时序游标 + 每动作已确认段数」三张状态。领域约束：同一动作的已确认段数不得超过 segments，总段数用尽后 confirm 必须恒返回 None。"""


class HitConfirmChain:
    """多段动作每段都要单独确认：确认过的段不能重复触发，段数用完必须停。构造参数 delay 与 buffer 为正整数，segments 为不小于 1 的整数，否则抛 ValueError。input(action, frame) 记录返回缓存列表；confirm(frame) 返回本次触发的动作或 None；consumed(action) 返回该动作已确认段数；chain() 返回当前已确认总段数；buffered() 返回缓存。边界：action 空串、frame 为负、frame 倒退、buffer 为 0、段数用尽后继续确认，都要给出确定行为；其中前四类抛 ValueError，段数用尽返回 None。硬性能：二十万次 input 与 confirm 交替执行总耗时不超过 200 毫秒；朴素做法每次重建缓存，必然超时。结构性要求：必须维护「环形缓存 + 时序游标 + 每动作已确认段数」三张状态。领域约束：同一动作的已确认段数不得超过 segments，总段数用尽后 confirm 必须恒返回 None。"""

    def __init__(self, delay, buffer, segments):
        """构造"""
        raise NotImplementedError

    def input(self, action, frame):
        """记录"""
        raise NotImplementedError

    def confirm(self, frame):
        """确认"""
        raise NotImplementedError

    def consumed(self, action):
        """已确认段数"""
        raise NotImplementedError

    def chain(self):
        """总段数"""
        raise NotImplementedError

    def buffered(self):
        """缓存"""
        raise NotImplementedError


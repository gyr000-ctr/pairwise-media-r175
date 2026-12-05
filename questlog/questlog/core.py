"""任务有前置链，目标又被多条任务共享，推进一个目标要同时解锁后继。构造参数 quests 是 任务 -> (目标列表, 前置列表) 的映射，否则抛 ValueError。advance(goal, n) 返回本次完成的任务名；done() 返回已完成按名升序；available() 返回可用任务；progress(quest) 返回已达成目标数。边界：目标不在任何任务、n 非正、前置成环、任务表为空，都要给出确定行为；其中前者抛 KeyError，其余抛 ValueError。硬性能：五千任务、二十万次推进总耗时不超过 300 毫秒；朴素做法每次全量重算，必然超时。结构性要求：必须维护「目标→受影响任务」反查索引，推进只更新相关任务。"""


class QuestLog:
    """任务有前置链，目标又被多条任务共享，推进一个目标要同时解锁后继。构造参数 quests 是 任务 -> (目标列表, 前置列表) 的映射，否则抛 ValueError。advance(goal, n) 返回本次完成的任务名；done() 返回已完成按名升序；available() 返回可用任务；progress(quest) 返回已达成目标数。边界：目标不在任何任务、n 非正、前置成环、任务表为空，都要给出确定行为；其中前者抛 KeyError，其余抛 ValueError。硬性能：五千任务、二十万次推进总耗时不超过 300 毫秒；朴素做法每次全量重算，必然超时。结构性要求：必须维护「目标→受影响任务」反查索引，推进只更新相关任务。"""

    def __init__(self, quests):
        """构造"""
        raise NotImplementedError

    def advance(self, goal, n):
        """推进"""
        raise NotImplementedError

    def done(self):
        """已完成"""
        raise NotImplementedError

    def available(self):
        """可用"""
        raise NotImplementedError

    def progress(self, quest):
        """进度"""
        raise NotImplementedError


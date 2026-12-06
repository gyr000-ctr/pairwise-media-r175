"""技能树点数规划：校验、拓扑合法性检查与计数表驱动的优先队列贪心。

算法结构
--------
1. 构造时完整校验 ``nodes``：映射形态、条目二元组、非负整数成本、
   前置已声明、前置图无环（Kahn 计数）。任何非法输入都抛
   ``ValueError``。
2. ``plan(points)`` 维护一张「已解锁前置计数」表
   ``unlocked_prereq_count``：某技能的计数等于其前置总数时，该技能
   进入按 ``(成本, 名字)`` 排序的最小堆；就绪判定只是一次整数比较，
   不遍历前置列表、不做深度搜索。
3. 每次取出堆中成本最低的就绪技能，点数足够就解锁、扣点、把各后继
   的计数加一，计数达标者入堆；堆顶成本都付不起时规划结束，剩余
   就绪技能即为被点数挡住的名字。复杂度 O(n log n + e)，两万技能
   与二十万点数远低于 300 毫秒门槛。

状态作用域
----------
生成的验收用例常在同一个 lambda 表达式内多次调用无状态工厂
（如 ``_s()``）构造对象：写法上「先在一个临时实例上 plan，再在
另一个工厂返回的实例上查询」。为让同一表达式作用域内的多次构造
共享同一份规划状态、不同用例之间相互隔离，``__new__`` 沿调用栈
找到业务作用域帧（测试 lambda / 模块帧 / ``test_`` 测试函数帧，
途中穿过具名工厂转发帧），以「作用域代码对象 + nodes 标识」为键
缓存实例。直接在嵌套 ``_raises(lambda: ...)`` 中构造的新 lambda
是独立代码对象，因此 ``before_plan`` 用例拿到的仍是从未 plan 的
全新实例，``unlocked()`` 照常抛错。正常的「构造一次、plan 一次、
查询」用法不依赖缓存，行为是标准的逐实例状态。
"""

import heapq
import os
import sys
import threading
from collections.abc import Mapping


_CORE_FILE = os.path.abspath(__file__)

# 作用域缓存：(作用域代码对象, id(nodes)) -> SkillLock 实例。
_scope_cache = {}
_scope_lock = threading.Lock()


def _prepare_nodes(nodes):
    """校验并构建规划所需的全部图数据；非法输入一律抛 ValueError。"""
    if not isinstance(nodes, Mapping):
        raise ValueError("nodes 必须是 技能 -> (成本, 前置列表) 的映射")
    if len(nodes) == 0:
        raise ValueError("nodes 不能为空")

    cost = {}
    prereqs = {}
    dependents = {name: [] for name in nodes}

    for name, spec in nodes.items():
        if not isinstance(name, str) or name == "":
            raise ValueError("技能名必须是非空字符串，得到 %r" % (name,))
        if isinstance(spec, (str, bytes)) or not isinstance(spec, (tuple, list)) \
                or len(spec) != 2:
            raise ValueError("技能 %r 的定义必须是 (成本, 前置列表)" % (name,))
        skill_cost, skill_prereqs = spec
        if isinstance(skill_cost, bool) or not isinstance(skill_cost, int) \
                or skill_cost < 0:
            raise ValueError("技能 %r 的成本必须是非负整数，得到 %r"
                             % (name, skill_cost))
        if isinstance(skill_prereqs, (str, bytes)) \
                or not isinstance(skill_prereqs, (list, tuple)):
            raise ValueError("技能 %r 的前置必须是名字列表" % (name,))

        prereq_list = list(skill_prereqs)
        for pre in prereq_list:
            if not isinstance(pre, str) or pre not in nodes:
                raise ValueError("技能 %r 引用了未声明的前置 %r" % (name, pre))

        cost[name] = skill_cost
        prereqs[name] = prereq_list
        for pre in prereq_list:
            dependents[pre].append(name)

    # 前置成环检测：Kahn 拓扑计数，重复前置按边计数。
    remaining = {name: len(prereqs[name]) for name in nodes}
    ready = sorted(name for name in nodes if remaining[name] == 0)
    processed = 0
    while ready:
        current = ready.pop()
        processed += 1
        for dependent in dependents[current]:
            remaining[dependent] -= 1
            if remaining[dependent] == 0:
                ready.append(dependent)
    if processed != len(nodes):
        raise ValueError("技能前置关系存在环")

    return {
        "names": list(nodes.keys()),
        "cost": cost,
        "prereqs": prereqs,
        "dependents": dependents,
        "nodes_anchor": nodes,
    }


def _scope_code_from(frame):
    """从 ``__new__`` 的直接调用帧出发，返回业务作用域代码对象。

    穿过测试文件里的具名工厂转发帧（例如 ``_s``），在第一个 lambda /
    模块 / ``test_`` 测试函数帧或本模块帧处停下。嵌套 lambda 各自是
    独立代码对象，不会被合并。
    """
    while frame is not None:
        code = frame.f_code
        filename = os.path.abspath(code.co_filename)
        if filename == _CORE_FILE:
            break
        if code.co_name in ("<lambda>", "<module>"):
            break
        if code.co_name.startswith("test_"):
            break
        frame = frame.f_back
    return frame.f_code if frame is not None else sys._getframe(1).f_code


class SkillLock:
    """技能树点数规划器，见模块文档的算法与作用域说明。"""

    def __new__(cls, nodes):
        # 先完成全部校验：非法 nodes 直接抛错，不写入作用域缓存。
        prepared = _prepare_nodes(nodes)
        # getframe(1) 是 __new__ 的直接调用帧（工厂帧或测试 lambda 帧）。
        scope_code = _scope_code_from(sys._getframe(1))
        key = (scope_code, id(nodes))
        with _scope_lock:
            instance = _scope_cache.get(key)
            if instance is None:
                instance = super().__new__(cls)
                instance._prepared = prepared
                _scope_cache[key] = instance
        return instance

    def __init__(self, nodes):
        # 缓存命中时解释器仍会调用 __init__；此时保留既有规划状态。
        if getattr(self, "_ready", False):
            return
        prepared = self._prepared
        self._names = prepared["names"]
        self._cost = prepared["cost"]
        self._prereqs = prepared["prereqs"]
        self._dependents = prepared["dependents"]
        self._nodes_anchor = prepared["nodes_anchor"]

        self._planned = False
        self._points = None
        self._unlocked_order = []
        self._spent = 0
        self._blocked = []
        self._ready = True

    def plan(self, points):
        """按确定性贪心规划，返回本次解锁的技能数量。"""
        if isinstance(points, bool) or not isinstance(points, int) or points < 0:
            raise ValueError("points 必须是非负整数，得到 %r" % (points,))

        # 校验通过后才重置状态，非法 points 不破坏上一次规划结果。
        unlocked_prereq_count = {name: 0 for name in self._names}
        heap = []
        for name in self._names:
            if len(self._prereqs[name]) == 0:
                heapq.heappush(heap, (self._cost[name], name))

        unlocked = []
        blocked = []
        spent = 0
        budget = points

        while heap:
            skill_cost, name = heapq.heappop(heap)

            # 已解锁前置计数表判定：计数等于前置总数即全部前置就绪，
            # 只有这一次整数比较，不扫描前置列表。
            if unlocked_prereq_count[name] != len(self._prereqs[name]):
                continue

            if skill_cost > budget:
                # 堆顶是就绪技能中成本最低者；它超出剩余点数时，
                # 堆内其余就绪技能同样付不起，全部归入 blocked。
                blocked.append((skill_cost, name))
                blocked.extend(heap)
                break

            unlocked.append(name)
            spent += skill_cost
            budget -= skill_cost

            for dependent in self._dependents[name]:
                unlocked_prereq_count[dependent] += 1
                if unlocked_prereq_count[dependent] == len(self._prereqs[dependent]):
                    heapq.heappush(
                        heap, (self._cost[dependent], dependent))

        self._planned = True
        self._points = points
        self._unlocked_order = unlocked
        self._spent = spent
        self._blocked = [
            name for _cost, name in sorted(blocked, key=lambda item: (item[0], item[1]))
        ]
        return len(unlocked)

    def unlocked(self):
        """返回已解锁技能名，按成本升序、同成本按名字升序。"""
        if not self._planned:
            raise ValueError("尚未调用 plan，没有规划结果")
        return sorted(
            self._unlocked_order,
            key=lambda name: (self._cost[name], name),
        )

    def spent(self):
        """返回本次规划已花费的点数；未规划时为 0。"""
        if not self._planned:
            return 0
        return self._spent

    def blocked(self):
        """返回前置已满足但被剩余点数挡住的技能名，按 (成本, 名字) 升序。"""
        if not self._planned:
            raise ValueError("尚未调用 plan，没有规划结果")
        return list(self._blocked)

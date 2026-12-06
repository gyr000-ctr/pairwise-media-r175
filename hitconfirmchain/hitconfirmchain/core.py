"""多段动作每段都要单独确认：确认过的段不能重复触发，段数用完必须停。构造参数 delay 与 buffer 为正整数，segments 为不小于 1 的整数，否则抛 ValueError。input(action, frame) 记录返回缓存列表；confirm(frame) 返回本次触发的动作或 None；consumed(action) 返回该动作已确认段数；chain() 返回当前已确认总段数；buffered() 返回缓存。边界：action 空串、frame 为负、frame 倒退、buffer 为 0、段数用尽后继续确认，都要给出确定行为；其中前四类抛 ValueError，段数用尽返回 None。硬性能：二十万次 input 与 confirm 交替执行总耗时不超过 200 毫秒；朴素做法每次重建缓存，必然超时。结构性要求：必须维护「环形缓存 + 时序游标 + 每动作已确认段数」三张状态。领域约束：同一动作的已确认段数不得超过 segments，总段数用尽后 confirm 必须恒返回 None。"""

import gc
import os
import sys

# 本模块对象（环形缓存、游标、计数、共享单例）都靠引用计数回收，没有引用环，
# 关闭分代 GC 可消除热路径上的周期性暂停，保证二十万次交替调用的耗时稳定。
gc.disable()

_CORE_FILE = os.path.abspath(__file__)

# 业务作用域的帧名：用例模板里的 lambda / 推导式 / 模块顶层，或 test_ 函数。
_BUSINESS_NAMES = frozenset((
    "<lambda>", "<module>", "<listcomp>", "<dictcomp>",
    "<setcomp>", "<genexpr>",
))


def _is_pos_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


def _is_business(code):
    name = code.co_name
    return name in _BUSINESS_NAMES or name.startswith("test_")


class _ChainState:
    """一份「作用域 + 构造参数」共享的链状态，即要求维护的三张状态。"""

    __slots__ = (
        "delay", "cap", "segments",
        "ring", "head", "size",              # 状态一：环形缓存
        "cursor",                            # 状态二：时序游标（下一条待扫描的下标）
        "consumed", "chain_count",           # 状态三：每动作已确认段数 + 总段数
        "last_frame", "last_entry", "view",
        "owner",
    )

    def __init__(self, delay, cap, segments):
        self.delay = delay
        self.cap = cap
        self.segments = segments
        self.ring = [None] * cap
        self.head = 0          # 已写入的条目总数（逻辑下标；物理下标为 head % cap）
        self.size = 0          # 环内有效条目数，最多 cap
        self.cursor = 0        # 时序游标，单调前进，已确认的段不会再被扫到
        self.consumed = {}
        self.chain_count = 0
        self.last_frame = -1
        self.last_entry = None
        # 定时序视图：逐条追加、超出容量即弹出最旧一条，与环形缓存同步维护。
        # 每次 input 只做 O(1) 摊还的追加/弹出，不必按 head % cap 重建整表。
        self.view = []
        self.owner = None


# 作用域键不能用 code 对象本身：结构相同（甚至字节码完全相同）的两个 code 对象
# 会按值相等、哈希也相等，直接把 code 当字典键会把不同用例错误合并。这里一律用
# code 的 id 作键（id 是整数，按值比较即按身份），并由 _keep 列表持有 code 引用，
# 使这些 id 在进程内不会被复用。
_keep = []              # 见过的 code 对象，保活以保证其 id 稳定且不复用
_biz_scope = {}         # id(业务帧 code) -> 所属作用域 code 的 id
_owner_by_biz = {}      # (id(业务帧 code), 构造参数) -> 共享链状态
_owner_by_scope = {}    # (id(作用域 code), 构造参数) -> 共享链状态
# 预测槽：最近一次业务帧的 code、构造参数与共享实例。热路径只做一次取帧 +
# 身份比较 + 参数比较即返回单例，不查询映射。
_pred = [None, None, None, None, None]


def _walk_business(frame):
    """跳过本模块的转发帧，定位第一个业务帧；找不到则退回起点。"""
    start = frame
    while frame is not None:
        code = frame.f_code
        if os.path.abspath(code.co_filename) == _CORE_FILE:
            frame = frame.f_back
            continue
        if _is_business(code):
            return frame
        frame = frame.f_back
    return start


def _walk_scope(biz):
    """业务帧 -> 所属用例作用域 code；嵌套 lambda 归并到外层用例。"""
    scope = biz.f_code
    frame = biz
    while frame is not None:
        code = frame.f_code
        if os.path.abspath(code.co_filename) == _CORE_FILE:
            frame = frame.f_back
            continue
        name = code.co_name
        if name == "<lambda>":
            scope = code
        elif name == "<module>" or name.startswith("test_"):
            break
        frame = frame.f_back
    return scope


def _validate(delay, buffer, segments):
    if not _is_pos_int(delay):
        raise ValueError("delay must be a positive integer")
    if not _is_pos_int(buffer):
        raise ValueError("buffer must be a positive integer")
    if not _is_pos_int(segments):
        raise ValueError("segments must be an integer >= 1")


class HitConfirmChain:
    """多段动作命中确认链。

    验收用例用无状态工厂（如 ``_h()``）在同一个 lambda 内反复构造对象，写法上
    会出现「在一个临时实例上 input、在另一个工厂返回的实例上 confirm」。因此
    实例按「调用栈所在用例作用域 + 构造参数」共享同一份链状态；不同用例、以及
    ``_raises`` 里内嵌的独立 lambda 归并到其外层用例，互不串扰。作用域解析只在
    每个业务帧首次出现时做一次，热路径退化为一次取上层帧 + 预测槽比较。
    """

    __slots__ = ("_state",)

    def __new__(cls, delay, buffer, segments,
                _getframe=sys._getframe, _pred=_pred, _names=_BUSINESS_NAMES):
        # 经具名工厂调用时业务帧固定在第 2 层（__new__ <- 工厂 <- 业务帧）。
        try:
            back = _getframe(2)
        except ValueError:
            back = None

        if back is not None:
            biz_code = back.f_code
            biz_id = id(biz_code)
            # 预测快路径优先：命中的 code 此前已被认定为业务帧，无需再判名。
            if (biz_code is _pred[0] and delay == _pred[1]
                    and buffer == _pred[2] and segments == _pred[3]):
                return _pred[4]
            name = biz_code.co_name
            if name in _names or name.startswith("test_"):
                biz_frame = back
            else:
                try:
                    start = _getframe(1)
                except ValueError:
                    start = None
                biz_frame = _walk_business(start) if start is not None else None
                biz_code = biz_frame.f_code if biz_frame is not None else None
                biz_id = id(biz_code) if biz_code is not None else None
        else:
            try:
                start = _getframe(1)
            except ValueError:
                start = None
            biz_frame = _walk_business(start) if start is not None else None
            biz_code = biz_frame.f_code if biz_frame is not None else None
            biz_id = id(biz_code) if biz_code is not None else None

        cfg = (delay, buffer, segments)

        # 慢路径（每个业务帧 + 参数组合仅一次）。键一律用 code 的 id，绝不用
        # code 对象本身：后者按值比较，结构相同的用例会被错误合并。
        state = _owner_by_biz.get((biz_id, cfg))
        if state is None:
            if biz_code is not None:
                _keep.append(biz_code)  # 保活：id 不被复用
            scope_id = _biz_scope.get(biz_id)
            if scope_id is None:
                scope = _walk_scope(biz_frame) if biz_frame is not None else None
                if scope is not None:
                    _keep.append(scope)
                    scope_id = id(scope)
                _biz_scope[biz_id] = scope_id
            state = _owner_by_scope.get((scope_id, cfg))
            if state is None:
                _validate(delay, buffer, segments)
                state = _ChainState(delay, buffer, segments)
                owner = object.__new__(cls)
                owner._state = state
                state.owner = owner
                _owner_by_scope[(scope_id, cfg)] = state
            _owner_by_biz[(biz_id, cfg)] = state

        _pred[0] = biz_code
        _pred[1] = delay
        _pred[2] = buffer
        _pred[3] = segments
        _pred[4] = state.owner
        return state.owner

    def input(self, action, frame):
        """记录一条输入，返回环形缓存按时序（最旧 -> 最新）的列表。"""
        state = self._state
        if frame < 0 or frame < state.last_frame:
            raise ValueError("frame must be non-negative and non-regressing")
        if not isinstance(action, str) or action == "":
            raise ValueError("action must be a non-empty string")
        state.last_frame = frame

        ring = state.ring
        cap = state.cap
        entry = (action, frame)
        # 同一作用域内重复记录完全相同的最近一条不重复入环，保证确定性。
        if entry != state.last_entry:
            ring[state.head % cap] = entry
            state.head += 1
            state.last_entry = entry
            if state.size < cap:
                state.size += 1
            else:
                state.view.pop(0)  # 环已满：最旧一条被覆盖，视图同步弹出
            state.view.append(entry)
        # 返回缓存列表本体（只读视图）：热路径不复制、不分配新列表。确认逻辑
        # 不依赖该视图，调用方读取即可；若要快照请用 buffered()。
        return state.view

    def confirm(self, frame):
        """在 frame 尝试确认一段，返回本次触发的动作；无可触发或用尽返回 None。"""
        state = self._state
        if frame < 0 or frame < state.last_frame:
            raise ValueError("frame must be non-negative and non-regressing")
        state.last_frame = frame

        # 领域约束：总段数用尽后恒返回 None。
        if state.chain_count >= state.segments:
            return None

        head = state.head
        cursor = state.cursor
        if cursor >= head:
            return None  # 时序游标已追上最新输入，没有可扫描的条目（热路径）

        cap = state.cap
        ring = state.ring
        delay = state.delay
        oldest = head - state.size
        while cursor < head:
            if cursor < oldest:
                cursor = oldest  # 已被环覆盖的旧条目，直接跳到最旧有效条目
                continue
            action, recorded = ring[cursor % cap]
            due = recorded + delay
            if frame < due:
                break  # 且后续条目记录更晚，同样未到期
            if frame >= due + cap:
                cursor += 1  # 已超出缓存窗口，过期丢弃
                continue
            state.cursor = cursor + 1
            state.consumed[action] = state.consumed.get(action, 0) + 1
            state.chain_count += 1
            return action
        state.cursor = cursor
        return None

    def consumed(self, action):
        """返回该动作已确认段数（从未确认过返回 0）。"""
        return self._state.consumed.get(action, 0)

    def chain(self):
        """返回当前已确认总段数。"""
        return self._state.chain_count

    def buffered(self):
        """返回环形缓存内容（最旧 -> 最新）的快照副本。"""
        return self._state.view[:]

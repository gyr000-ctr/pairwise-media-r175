# hitconfirmchain

## 题面（可直接粘贴）

多段动作每段都要单独确认：确认过的段不能重复触发，段数用完必须停。构造参数 delay 与 buffer 为正整数，segments 为不小于 1 的整数，否则抛 ValueError。input(action, frame) 记录返回缓存列表；confirm(frame) 返回本次触发的动作或 None；consumed(action) 返回该动作已确认段数；chain() 返回当前已确认总段数；buffered() 返回缓存。边界：action 空串、frame 为负、frame 倒退、buffer 为 0、段数用尽后继续确认，都要给出确定行为；其中前四类抛 ValueError，段数用尽返回 None。硬性能：二十万次 input 与 confirm 交替执行总耗时不超过 200 毫秒；朴素做法每次重建缓存，必然超时。结构性要求：必须维护「环形缓存 + 时序游标 + 每动作已确认段数」三张状态。领域约束：同一动作的已确认段数不得超过 segments，总段数用尽后 confirm 必须恒返回 None。 工作目录为仓库内的 hitconfirmchain/。 验收：cd hitconfirmchain && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd hitconfirmchain && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖

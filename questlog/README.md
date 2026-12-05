# questlog

## 题面（可直接粘贴）

任务有前置链，目标又被多条任务共享，推进一个目标要同时解锁后继。构造参数 quests 是 任务 -> (目标列表, 前置列表) 的映射，否则抛 ValueError。advance(goal, n) 返回本次完成的任务名；done() 返回已完成按名升序；available() 返回可用任务；progress(quest) 返回已达成目标数。边界：目标不在任何任务、n 非正、前置成环、任务表为空，都要给出确定行为；其中前者抛 KeyError，其余抛 ValueError。硬性能：五千任务、二十万次推进总耗时不超过 300 毫秒；朴素做法每次全量重算，必然超时。结构性要求：必须维护「目标→受影响任务」反查索引，推进只更新相关任务。 工作目录为仓库内的 questlog/。 验收：cd questlog && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd questlog && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖

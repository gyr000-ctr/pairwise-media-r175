# skilllock

## 题面（可直接粘贴）

技能树有点数与前缀依赖，解锁顺序影响能拿多少。构造参数 nodes 是 技能 -> (成本, 前置列表) 的映射，否则抛 ValueError。plan(points) 返回最多解锁数；unlocked() 返回名字按成本升序、同成本按名升序；spent() 返回花费；blocked() 返回被点数挡住的名字。边界：成本为负、前置未声明、前置成环、points 为负，都要给出确定行为；全部抛 ValueError。硬性能：两万技能、二十万点数规划一次总耗时不超过 300 毫秒；朴素做法穷举组合，必然超时。结构性要求：必须维护「已解锁前置计数」表，判定只做一次比较，不得深度搜索。 工作目录为仓库内的 skilllock/。 验收：cd skilllock && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd skilllock && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖

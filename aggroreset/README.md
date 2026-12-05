# aggroreset

## 题面（可直接粘贴）

仇恨复位分档：轻复位只降一截，重复位清空但保留最近来源。构造参数 keep_ratio 为 [0,1] 内有限数，否则抛 ValueError。add(source, amount) 累加返回新值；soft_reset() 返回受影响数；hard_reset() 返回清空数；top(k) 返回前 k 名。边界：source 空串、amount 非正、keep_ratio 越界、k 为负，都要给出确定行为；全部抛 ValueError。硬性能：十万次 add 与 soft_reset 交替执行总耗时不超过 250 毫秒；朴素做法遍历全部来源改写，必然超时。结构性要求：必须维护「全局代际系数」，复位只改一个系数，不得遍历来源。 工作目录为仓库内的 aggroreset/。 验收：cd aggroreset && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd aggroreset && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖

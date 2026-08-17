# Storyboard contract

## 目的

用机器可读状态链把算法正确性与 PPT 视觉层分开。`storyboard.json` 是逐帧页的事实来源，不是页面样式清单。

## 顶层字段

- `schema_version`：当前为 `1`。
- `title`：课件标题。
- `kind`：`knowledge-point` 或 `problem`。
- `learning_objective`：一个可观察的学习结果。
- `sample`：包含 `input`、`expected_output`、`why_this_sample`。
- `state_legend`：视觉对象及其含义，至少一项。
- `frames`：按顺序排列的状态帧，至少两帧。

## 帧字段

- `id`：使用连续的 `F00`、`F01`……编号。
- `phase`：如 `setup`、`descend`、`update`、`merge`、`verify`。
- `title`：面向学习者的动作结论。
- `action`：本帧唯一原子动作。
- `before_state` / `after_state`：稳定的状态 ID。除第一帧外，当前 `before_state` 必须等于上一帧 `after_state`。
- `changed`：明确列出发生变化的对象，至少一项。
- `unchanged`：指出刻意保持不变的对象，至少一项。
- `invariant`：说明为什么状态仍合法。
- `code_refs`：对应函数名或代码行区间，至少一项。
- `visual_focus`：本页高亮的稳定对象 ID，至少一项。

状态 ID 引用状态快照，不把完整快照重复塞进每个帧。生成器可另写 `states.json`，或把快照放入顶层可选字段 `states`。

## 样例选择

优先选一条连续状态链覆盖以下内容中的多数：

- 左右或真假两个关键分支；
- 一次结构修改与一次查询；
- 边界位置、空子树、重复值或懒标记叠加；
- 可人工核对的最终输出。

若一个样例无法自然覆盖全部关键分支，可增加一个“最小反例”段，但不要在主序列中频繁重置状态。

## 知识点型与题目型

- 知识点型：先讲不变量和原子操作，再用综合样例串联操作。
- 题目型：先锁定输入输出和约束，再解释建模、数据结构、完整执行链与代码映射。

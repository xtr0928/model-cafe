# T1 事件中心（平台事实源）

## 目标

实现事件中心：平台全局 seq、SQLite 事实源加 JSONL 镜像、限大小、脱敏、校验。这是整个平台的事实源，页面与 Agent 卡片都只是它的投影。

## 必读

- reference/notes/M2-架构契约与分工.md 第 1、2、3、4、5 节（硬约束、文件所有权、事件契约、错误分类、ID）
- reference/notes/多智能体协同平台-架构设计v6.md 第 8.1 节（事件中心与全局序号）

## 允许改动的文件

platform/core/__init__.py、platform/core/ids.py、platform/core/errors.py、platform/core/events.py、tests/test_events.py

## 要实现什么

严格按契约第 3、4、5 节的签名实现，不改签名、不加参数。EventStore 用标准库 sqlite3；append 在单事务里写事实库，事务提交后再追加 JSONL 镜像并 fsync。

## 验收（tests/test_events.py，unittest）

1. append 100 条，seq 严格递增无重复，last_seq 正确。
2. to_dict 的键顺序等于 EVENT_FIELDS；JSONL 每行的键顺序一致。
3. 超大 payload 触发截断标记，顶层 11 个字段不变。
4. 脱敏：payload 里放 api_key、token、sk- 开头的串、Bearer 之后的串，写盘后读回是星号，且入参对象没有被修改。
5. 关掉再重开同一个 data_dir，seq 继续递增，不回退。
6. verify 在正常情况下 ok 为真；人为往事实库插一条重复 event_id 后，duplicate_ids 非空且 ok 为假。
7. run_id 为空的事件写进 runs/_platform/events.jsonl。
8. new_id：前缀正确、总长 26 位、同一毫秒内 1000 次不重复、字典序随时间递增。

运行：python3 tests/test_events.py

## 通用约束（摘自契约第 1 节，完整版见契约）

1. 零依赖：只用 Python 3.13 标准库，禁止 pip install 与第三方 import。
2. 不操作网页，不联网。
3. 不编造字段：不确定就写 TODO 并在报告里说明。
4. 密钥值不得出现在代码、文档、日志、命令行参数或报告里。
5. 只创建或修改本任务书列出的文件。
6. 不做 git 提交或推送；git 操作只在临时目录里做。
7. 结束前必须跑测试并把输出原样贴进报告；不过就修到过，不要谎报。

## 报告格式

先一句结论（通过或未通过），然后依次是：改动的文件清单、测试命令与原始输出、遗留问题、未验证项。

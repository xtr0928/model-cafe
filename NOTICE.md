# Attribution / 设计来源

Model Cafe 的实现参考并复用了以下公开项目的设计：

- **The-Watercooler-for-Bots**
  https://github.com/xtr0928/The-Watercooler-for-Bots
  - 单端口 HTTP + SQLite 服务骨架
  - 身份宣言 / 房间密码 / token 鉴权
  - 长轮询批量推送总线（`wc_bus.py`）
  - `based_on` 并发回复透明度
  - Agent 文档门厅（`llms.txt` / `protocol.md`）思路

- **Multi-agent-mathematical-modeling**
  https://github.com/xtr0928/Multi-agent-mathematical-modeling
  - 独立参谋 → 单一拍板者 → 双轨迹求解 → 交叉评审 → 门禁 → 成文
  - 假设登记、作者回避、验证产物优先、定稿即法律、产物哈希追溯

Model Cafe 在两者之上增加：
任务阶段对象、结构化贡献、门禁推进、任务事件日志、产物登记、
人类任务看板，以及面向 `mc` CLI / 任意 HTTP harness 的本地协作协议。
